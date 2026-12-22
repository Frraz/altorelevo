"use client";

import { Canvas, useFrame } from "@react-three/fiber";
import { ContactShadows, OrbitControls } from "@react-three/drei";
import { Suspense, useEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";
import { createPrintUniforms } from "./print-material";
import { usePreparedModel } from "./models";
import { Studio } from "./studio";

/** Materiais do mapa, da faixa mais baixa (mar) à mais alta (picos). */
const BANDS = ["pla-azul", "pla-verde", "pla-terra", "pla-branco"];

function Map({ colors }: { colors: string[] }) {
  const u = useMemo(() => createPrintUniforms(), []);
  // cores vivas: cada material do mapa aponta para uma destas e muda suavemente
  const live = useMemo(() => BANDS.map(() => new THREE.Color()), []);
  const recolor = useMemo(() => Object.fromEntries(BANDS.map((b, i) => [b, live[i]])), [live]);
  const model = usePreparedModel("mapa-topografico", u, { recolor });
  const target = useMemo(() => BANDS.map(() => new THREE.Color()), []);

  const first = useRef(true);
  useEffect(() => {
    colors.forEach((c, i) => {
      target[i].set(c);
      if (first.current) live[i].set(c);
    });
    first.current = false;
  }, [colors, target, live]);

  useFrame((_, dt) => {
    live.forEach((c, i) => c.lerp(target[i], 1 - Math.exp(-dt * 6)));
  });

  return (
    <group scale={1.25} position-y={-0.2}>
      {model.printed.map((p, i) => (
        <mesh key={i} geometry={p.geometry} material={p.material} />
      ))}
    </group>
  );
}

export default function ColorScene({ colors, still = false }: { colors: string[]; still?: boolean }) {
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
    <div ref={host} className="h-full w-full cursor-grab active:cursor-grabbing">
      <Canvas
        dpr={[1, 1.5]}
        frameloop={active ? "always" : "never"}
        camera={{ position: [0, 2.6, 3.4], fov: 30 }}
        gl={{ antialias: true, alpha: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.05 }}
        onCreated={({ gl }) => {
          if (window.matchMedia("(pointer: coarse)").matches) gl.domElement.style.touchAction = "pan-y";
        }}
        aria-hidden
      >
        <hemisphereLight args={["#fff3dd", "#3a0d18", 0.8]} />
        <directionalLight position={[-3, 4, 2]} intensity={1.5} color="#fff4e2" />
        <Studio />
        <Suspense fallback={null}>
          <Map colors={colors} />
        </Suspense>
        <ContactShadows position={[0, -0.21, 0]} opacity={0.5} scale={4} blur={2.4} far={1} color="#0d0205" />
        <OrbitControls
          makeDefault
          target={[0, 0, 0]}
          enableZoom={false}
          enablePan={false}
          minPolarAngle={0.35}
          maxPolarAngle={1.3}
          rotateSpeed={0.6}
          autoRotate={!still}
          autoRotateSpeed={0.6}
          enableDamping
        />
      </Canvas>
    </div>
  );
}
