import * as THREE from "three";

/**
 * Vaso paramétrico torcido (7 lóbulos), como os que a A1 imprime em modo vaso.
 * Altura 2 (mundo), base em y = 0. Parede com espessura e fundo fechado.
 */
const LOBES = 7;
const TWIST = 2.2;
export const profile = (v: number) => {
  // bojo embaixo, cintura, boca levemente aberta
  const belly = Math.sin(Math.PI * Math.min(1, v * 1.15)) * 0.22;
  const neck = -0.16 * Math.exp(-Math.pow((v - 0.78) / 0.12, 2));
  const lip = 0.08 * Math.pow(Math.max(0, v - 0.85) / 0.15, 2);
  return 0.42 + belly + neck + lip;
};
/** raio externo no ângulo a e altura relativa v */
export const radiusAt = (v: number, a: number) => profile(v) * (1 + 0.085 * Math.cos(LOBES * a + TWIST * v * Math.PI));

export function vaseGeometry({ radial = 168, rings = 150, height = 2 } = {}) {
  const shell = (outer: boolean) => {
    const pos: number[] = [];
    const t = outer ? 0 : 0.035;
    for (let j = 0; j <= rings; j++) {
      const v = j / rings;
      const y = v * height;
      for (let i = 0; i <= radial; i++) {
        const a = (i / radial) * Math.PI * 2;
        const r = Math.max(0.02, radiusAt(v, a) - t);
        pos.push(Math.cos(a) * r, y + (outer ? 0 : 0.04 * (1 - v)), Math.sin(a) * r);
      }
    }
    return pos;
  };
  const idx = (pos: number[], flip: boolean, offset: number) => {
    const out: number[] = [];
    for (let j = 0; j < rings; j++) {
      for (let i = 0; i < radial; i++) {
        const a = offset + j * (radial + 1) + i;
        const b = a + radial + 1;
        if (flip) out.push(a, a + 1, b, b, a + 1, b + 1);
        else out.push(a, b, a + 1, b, b + 1, a + 1);
      }
    }
    return out;
  };
  const outer = shell(true);
  const inner = shell(false);
  const n = outer.length / 3;
  const positions = [...outer, ...inner];
  const index = [...idx(outer, false, 0), ...idx(inner, true, n)];
  // borda da boca: liga anel externo ao interno
  const topO = rings * (radial + 1);
  for (let i = 0; i < radial; i++) {
    const a = topO + i;
    const b = n + topO + i;
    index.push(a, a + 1, b, b, a + 1, b + 1);
  }
  // fundo
  const c = positions.length / 3;
  positions.push(0, 0, 0);
  for (let i = 0; i < radial; i++) index.push(c, i, i + 1);

  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  g.setIndex(index);
  g.computeVertexNormals();
  return g;
}

/** Malha de modelagem: anéis + meridianos (como a viewport de um programa 3D). */
export function vaseWire({ rings = 22, meridians = 28, height = 2 } = {}) {
  const pts: number[] = [];
  const P = (v: number, a: number) => {
    const r = radiusAt(v, a);
    return [Math.cos(a) * r, v * height, Math.sin(a) * r];
  };
  const stepsA = 140;
  for (let j = 0; j <= rings; j++) {
    const v = j / rings;
    for (let i = 0; i < stepsA; i++) pts.push(...P(v, (i / stepsA) * Math.PI * 2), ...P(v, ((i + 1) / stepsA) * Math.PI * 2));
  }
  const stepsV = 80;
  for (let m = 0; m < meridians; m++) {
    const a = (m / meridians) * Math.PI * 2;
    for (let j = 0; j < stepsV; j++) pts.push(...P(j / stepsV, a), ...P((j + 1) / stepsV, a));
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  return g;
}
