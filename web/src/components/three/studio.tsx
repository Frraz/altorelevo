"use client";

import { Environment, Lightformer } from "@react-three/drei";

/** Estúdio fotográfico montado só com luzes de área (sem HDRI para baixar). */
export function Studio({ background = "#5a2030" }: { background?: string }) {
  return (
    <Environment resolution={256} frames={1}>
      <color attach="background" args={[background]} />
      <Lightformer form="rect" intensity={4} color="#fff1dc" position={[-4, 3, 4]} scale={[6, 3, 1]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={2.2} color="#ffd38a" position={[5, 1, 2]} scale={[3, 6, 1]} target={[0, 0, 0]} />
      <Lightformer form="circle" intensity={2} color="#ffffff" position={[0, 6, 1]} scale={3} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={0.8} color="#7a2236" position={[0, -3, -4]} scale={[10, 3, 1]} target={[0, 0, 0]} />
    </Environment>
  );
}
