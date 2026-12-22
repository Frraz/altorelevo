import * as THREE from "three";

/**
 * Uniforms compartilhados por todos os materiais de uma peça "sendo impressa".
 * uCut: altura (no espaço do objeto) até onde a peça já foi impressa.
 */
export type PrintUniforms = {
  uCut: { value: number };
  uGlow: { value: number };
  uLayerH: { value: number }; // altura de camada: largura da faixa quente sob o corte
  uGlowColor: { value: THREE.Color };
};

export function createPrintUniforms(layerH = 0.02): PrintUniforms {
  return {
    uCut: { value: 1e6 },
    uGlow: { value: 0 },
    uLayerH: { value: layerH },
    uGlowColor: { value: new THREE.Color("#ff9d3d") },
  };
}

type Shader = THREE.WebGLProgramParametersWithUniforms;

/**
 * Aplica o recorte de impressão num MeshStandard/PhysicalMaterial:
 * - descarta tudo acima de uCut;
 * - a face interna (backface) vira a "tampa" do corte, quente perto da borda.
 * `extra` permite somar outra modificação de shader (ex.: emissão da litofania).
 */
export function makePrintable<T extends THREE.MeshStandardMaterial>(
  mat: T,
  u: PrintUniforms,
  extra?: { key: string; patch: (shader: Shader) => void },
): T {
  mat.side = THREE.DoubleSide;
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u);
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vOPos;")
      .replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\nvOPos = transformed;");
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
varying vec3 vOPos;
uniform float uCut;
uniform float uGlow;
uniform float uLayerH;
uniform vec3 uGlowColor;`,
      )
      .replace(
        "#include <clipping_planes_fragment>",
        `#include <clipping_planes_fragment>
if (vOPos.y > uCut) discard;`,
      )
      .replace(
        "#include <dithering_fragment>",
        `#include <dithering_fragment>
// plástico recém-depositado: brilho quente logo abaixo do corte
float hot = smoothstep(uCut - 6.0 * uLayerH, uCut, vOPos.y) * uGlow;
if (!gl_FrontFacing) {
  // tampa do corte: superfície plana da camada sendo impressa
  gl_FragColor.rgb = diffuseColor.rgb * 0.55 + uGlowColor * 0.9 * uGlow;
} else {
  gl_FragColor.rgb += uGlowColor * hot * 0.85;
}`,
      );
    extra?.patch(shader);
  };
  mat.customProgramCacheKey = () => `printable-${extra?.key ?? ""}`;
  return mat;
}
