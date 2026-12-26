"use client";

import { useMemo } from "react";
import * as THREE from "three";
import { useGLTF } from "@react-three/drei";
import { useControls } from "leva";

const MODEL_PATH = "/models/hemsedal-landscape.glb";

export default function World() {
  const { scene } = useGLTF(MODEL_PATH);

  // Window glow intensity — tunable via Leva (root AGENTS.md rule 4).
  const { glowIntensity } = useControls("Window Glow", {
    glowIntensity: { value: 2.0, min: 0, max: 6, step: 0.1 },
  });

  // Warm accent from the CSS design token (palette sync, rule 6).
  const accent = useMemo(() => {
    if (typeof document === "undefined") return "#e8a54b";
    const v = getComputedStyle(document.documentElement)
      .getPropertyValue("--color-accent")
      .trim();
    return v || "#e8a54b";
  }, []);

  // Clone the scene so we can mutate materials without affecting the cached original
  const clonedScene = useMemo(() => {
    const clone = scene.clone(true);
    clone.traverse((child) => {
      if (child instanceof THREE.Mesh) {
        child.castShadow = false;
        child.receiveShadow = false;

        const hasVertexColors = child.geometry.attributes.color !== undefined;
        // Meshes named *_glow (cabin windows) get an emissive material so
        // they genuinely emit warm light — the cozy factor (M2 decision).
        const isGlow = child.name.toLowerCase().includes("glow");

        child.material = new THREE.MeshStandardMaterial({
          vertexColors: hasVertexColors,
          // Omit `color` entirely for vertex-colored meshes — passing
          // `color: undefined` makes three.js log a warning per mesh.
          ...(hasVertexColors ? {} : { color: new THREE.Color("#8a97a5") }),
          ...(isGlow
            ? {
                color: new THREE.Color("#151b24"),
                emissive: new THREE.Color(accent),
                emissiveIntensity: glowIntensity,
              }
            : {}),
          roughness: 0.9,
          metalness: 0.0,
          fog: true,
          // Safety net for hand-built asset meshes (cup lathe, steam
          // ribbons) whose face winding may face inward.
          side: THREE.DoubleSide,
        });
      }
    });
    return clone;
  }, [scene, accent, glowIntensity]);

  return <primitive object={clonedScene} />;
}

// Preload the model so Suspense resolves quickly
useGLTF.preload(MODEL_PATH);
