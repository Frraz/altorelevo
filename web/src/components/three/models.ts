"use client";

import { useGLTF } from "@react-three/drei";
import { useMemo } from "react";
import * as THREE from "three";
import { makePrintable, type PrintUniforms } from "./print-material";

export const modelUrl = (slug: string) => `/modelos/${slug}.glb`;

/** Carrega um GLB comprimido com meshopt (decoder embutido, sem Draco/CDN). */
export function useModel(slug: string) {
  return useGLTF(modelUrl(slug), false, true);
}

export function preloadModel(slug: string) {
  useGLTF.preload(modelUrl(slug), false, true);
}

export type PreparedPart = { geometry: THREE.BufferGeometry; material: THREE.Material; name: string };

export type PreparedModel = {
  /** partes impressas (recebem o corte de impressão) */
  printed: PreparedPart[];
  /** partes que não são impressas (argola de metal, celular): entram depois */
  extras: PreparedPart[];
  /** altura da peça já normalizada (base em y = 0) */
  height: number;
  /** profundidade (z) da peça normalizada */
  depth: number;
};

/** Malhas que não são filamento: aparecem só depois da impressão. */
const isExtra = (mesh: THREE.Mesh) => {
  const mat = mesh.material as THREE.Material;
  return /^(metal|tela)/.test(mat.name) || /^(celular|tela)/.test(mesh.name);
};

/**
 * Litofania: a imagem aparece pela espessura. A luminosidade de cada vértice
 * (atributo COLOR_0, gravado no Blender) controla a emissão da cúpula.
 */
function lithophaneMaterial(u: PrintUniforms, lit: { value: number }) {
  const mat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(0.3, 0.2, 0.14),
    roughness: 0.6,
    emissive: new THREE.Color(1, 0.62, 0.3),
    emissiveIntensity: 1,
  });
  return makePrintable(mat, u, {
    key: "lito",
    patch: (s) => {
      s.uniforms.uLit = lit;
      s.vertexShader = s.vertexShader
        .replace("#include <common>", "#include <common>\nattribute vec4 color;\nvarying float vBrilho;")
        .replace("#include <begin_vertex>", "#include <begin_vertex>\nvBrilho = color.r;");
      s.fragmentShader = s.fragmentShader
        .replace("#include <common>", "#include <common>\nvarying float vBrilho;\nuniform float uLit;")
        .replace(
          "#include <emissivemap_fragment>",
          "#include <emissivemap_fragment>\ntotalEmissiveRadiance *= vBrilho * 2.4 * uLit;",
        );
    },
  });
}

/**
 * Prepara a cena de um GLB para a vitrine:
 * - aplica as transformações dos nós direto na geometria (o corte de impressão
 *   trabalha no espaço da peça inteira, de baixo para cima);
 * - centraliza em x/z, apoia a base em y = 0 e normaliza o tamanho (raio 1);
 * - troca os materiais por versões "imprimíveis" que compartilham `u`.
 */
export function usePreparedModel(
  slug: string,
  u: PrintUniforms,
  opts: { lit?: { value: number }; recolor?: Record<string, THREE.Color> } = {},
): PreparedModel {
  const { scene } = useModel(slug);
  const { lit, recolor } = opts;
  return useMemo(() => {
    scene.updateMatrixWorld(true);
    const meshes: THREE.Mesh[] = [];
    scene.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) meshes.push(o as THREE.Mesh);
    });

    const box = new THREE.Box3();
    const baked = meshes.map((m) => {
      const g = m.geometry.clone();
      // atributos quantizados (KHR_mesh_quantization) viram float antes de transformar
      for (const key of Object.keys(g.attributes)) {
        const a = g.attributes[key] as THREE.BufferAttribute;
        if (a.normalized || !(a.array instanceof Float32Array)) {
          const f = new Float32Array(a.count * a.itemSize);
          for (let i = 0; i < a.count; i++)
            for (let c = 0; c < a.itemSize; c++) f[i * a.itemSize + c] = a.getComponent(i, c);
          g.setAttribute(key, new THREE.BufferAttribute(f, a.itemSize));
        }
      }
      g.applyMatrix4(m.matrixWorld);
      g.computeBoundingBox();
      box.union(g.boundingBox!);
      return { mesh: m, geometry: g };
    });

    const center = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());
    const sphere = Math.hypot(size.x, size.y, size.z) / 2;
    const k = 1 / sphere;

    const printed: PreparedPart[] = [];
    const extras: PreparedPart[] = [];
    const cache = new Map<THREE.Material, THREE.Material>();
    for (const { mesh, geometry } of baked) {
      geometry.translate(-center.x, -box.min.y, -center.z);
      geometry.scale(k, k, k);
      geometry.computeBoundingSphere();
      const src = mesh.material as THREE.MeshStandardMaterial;
      const extra = isExtra(mesh);
      let material = cache.get(src);
      if (!material) {
        if (src.name === "litofania" && lit) {
          material = lithophaneMaterial(u, lit);
        } else {
          const m = src.clone();
          m.vertexColors = false;
          if (recolor?.[src.name]) m.color = recolor[src.name];
          if (src.name === "tela") {
            // tela desligada: vidro escuro com um leve tom azulado
            m.emissive = new THREE.Color("#1a2445");
            m.emissiveIntensity = 1;
            m.roughness = 0.08;
          }
          material = extra ? m : makePrintable(m, u);
        }
        cache.set(src, material);
      }
      (extra ? extras : printed).push({ geometry, material, name: mesh.name });
    }
    return { printed, extras, height: size.y * k, depth: size.z * k };
  }, [scene, u, lit, recolor]);
}
