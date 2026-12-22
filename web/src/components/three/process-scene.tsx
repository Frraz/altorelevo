"use client";

import { Canvas, useFrame } from "@react-three/fiber";
import { ContactShadows } from "@react-three/drei";
import { useEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";
import { createPrintUniforms, makePrintable } from "./print-material";
import { Studio } from "./studio";
import { vaseGeometry, vaseWire } from "./vase";

const ss = THREE.MathUtils.smoothstep;
const H = 2;

/**
 * progress (0..1) vem do scroll:
 * 0.00–0.20 conversa (esboço em linhas surgindo) · 0.20–0.40 modelagem (malha)
 * 0.40–0.70 impressão (camadas + bico) · 0.70–0.85 acabamento · 0.85–1 entrega
 */
function Vase({ progress, still }: { progress: React.RefObject<number>; still: boolean }) {
  const u = useMemo(() => createPrintUniforms(0.018), []);
  const solid = useMemo(() => vaseGeometry(), []);
  const wire = useMemo(() => vaseWire(), []);
  const mat = useMemo(
    () =>
      makePrintable(
        new THREE.MeshPhysicalMaterial({
          color: "#e9b55c",
          roughness: 0.45,
          metalness: 0.08,
          clearcoat: 0.6,
          clearcoatRoughness: 0.3,
          sheen: 0.5,
          sheenColor: new THREE.Color("#ffd58a"),
        }),
        u,
      ),
    [u],
  );
  const clip = useMemo(() => new THREE.Plane(new THREE.Vector3(0, -1, 0), 0), []);
  const wireMat = useMemo(
    () => new THREE.LineBasicMaterial({ color: "#efc77d", transparent: true, opacity: 0, clippingPlanes: [clip] }),
    [clip],
  );
  const group = useRef<THREE.Group>(null);
  const nozzle = useRef<THREE.Group>(null);
  const smooth = useRef(0);

  useFrame((state, dt) => {
    const target = still ? 1 : (progress.current ?? 0);
    smooth.current = THREE.MathUtils.damp(smooth.current, target, 6, dt);
    const p = smooth.current;

    // conversa + modelagem: linhas surgem de baixo para cima e somem quando a impressão começa
    clip.constant = (group.current?.position.y ?? -1.05) + (H + 0.1) * ss(p, 0.02, 0.24);
    wireMat.opacity = 0.75 * ss(p, 0.02, 0.1) * (1 - ss(p, 0.44, 0.52));

    // impressão
    const pr = ss(p, 0.42, 0.7);
    const layers = Math.round((H + 0.05) / u.uLayerH.value);
    u.uCut.value = pr <= 0 ? -1 : pr >= 1 ? 1e6 : Math.ceil(pr * layers) * u.uLayerH.value;
    const printing = pr > 0 && pr < 1;
    u.uGlow.value = THREE.MathUtils.damp(u.uGlow.value, printing ? 1 : 0, 4, dt);
    // acabamento: o brilho de PLA seda aparece
    mat.roughness = 0.45 - 0.2 * ss(p, 0.72, 0.84);

    if (nozzle.current) {
      const a = state.clock.elapsedTime * 5;
      nozzle.current.visible = printing;
      nozzle.current.position.set(Math.cos(a) * 0.58, Math.min(u.uCut.value, H) + 0.02, Math.sin(a) * 0.58);
    }

    if (group.current) {
      // entrega: a peça sobe um pouco e gira para a vitrine
      group.current.rotation.y += dt * (0.18 + 0.5 * ss(p, 0.85, 1));
      group.current.position.y = -1.05 + 0.12 * ss(p, 0.86, 1);
    }
  });

  return (
    <group ref={group} position={[0, -1.05, 0]}>
      <mesh geometry={solid} material={mat} />
      <lineSegments geometry={wire} material={wireMat} />
      <group ref={nozzle} visible={false}>
        <mesh position={[0, 0.2, 0]}>
          <boxGeometry args={[0.22, 0.18, 0.18]} />
          <meshPhysicalMaterial color="#d9a04a" metalness={0.7} roughness={0.3} />
        </mesh>
        <mesh position={[0, 0.07, 0]} rotation={[Math.PI, 0, 0]}>
          <coneGeometry args={[0.07, 0.1, 24]} />
          <meshPhysicalMaterial color="#f0c46c" metalness={0.85} roughness={0.22} />
        </mesh>
        <mesh position={[0, 0.015, 0]}>
          <sphereGeometry args={[0.012, 12, 12]} />
          <meshBasicMaterial color="#ffb45a" toneMapped={false} />
        </mesh>
      </group>
    </group>
  );
}

export default function ProcessScene({ progress, still = false }: { progress: React.RefObject<number>; still?: boolean }) {
  const host = useRef<HTMLDivElement>(null);
  const [active, setActive] = useState(false);
  useEffect(() => {
    const el = host.current;
    if (!el) return;
    const io = new IntersectionObserver(([e]) => setActive(e.isIntersecting));
    io.observe(el);
    return () => io.disconnect();
  }, []);
  return (
    <div ref={host} className="h-full w-full">
      <Canvas
        dpr={[1, 1.75]}
        frameloop={active ? "always" : "never"}
        camera={{ position: [0, 0.9, 5.4], fov: 32 }}
        gl={{ antialias: true, alpha: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.05 }}
        onCreated={({ gl, camera }) => {
          gl.localClippingEnabled = true;
          camera.lookAt(0, 0, 0);
        }}
        aria-hidden
      >
        <hemisphereLight args={["#fff3dd", "#3a0d18", 0.9]} />
        <directionalLight position={[-3, 4, 5]} intensity={1.3} color="#fff4e2" />
        <Studio />
        <Vase progress={progress} still={still} />
        <ContactShadows position={[0, -1.06, 0]} opacity={0.55} scale={5} blur={2.4} far={2} color="#0d0205" />
      </Canvas>
    </div>
  );
}
