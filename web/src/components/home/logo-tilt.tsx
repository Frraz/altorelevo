"use client";

import type { ReactNode } from "react";
import giro from "@/content/giro.json";
import { Turntable, type FrameSet } from "@/components/turntable";

const quadros = giro as Record<string, FrameSet>;

/** Placa do logo: a foto inclina seguindo o mouse (sequência do Blender); sem ela, a foto fixa. */
export function LogoTilt({ fallback }: { fallback: ReactNode }) {
  const frames = quadros["logo-placa"];
  if (!frames) return <>{fallback}</>;
  return (
    <Turntable
      slug="logo-placa"
      frames={frames}
      modo="inclinar"
      label="Placa com o logo da Alto Relevo impresso em relevo, em quatro cores. Mova o mouse para inclinar."
    />
  );
}
