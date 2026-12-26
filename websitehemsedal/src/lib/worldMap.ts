// Code-side mirror of Plans/03 - world-map.md
// All coordinates in world units (1 unit = 1 meter, Y is up)

export interface Zone {
  id: string;
  name: string;
  /** Axis-aligned bounding box [minX, minZ, maxX, maxZ] */
  bounds: [number, number, number, number];
  /** Center point [x, y, z] */
  center: [number, number, number];
  description: string;
}

export const ZONES: Zone[] = [
  {
    id: "valley-floor",
    name: "Valley Floor",
    bounds: [-14, -50, 14, 35],
    center: [0, 3, -5],
    description:
      "The heart of the scene. The narrow flat floor of a V-shaped valley (axis north-south) where the cabin sits, the trailhead begins, and the group gathers. Steep walls rise beyond |x| ~ 14; the valley opens to the south.",
  },
  {
    id: "north-ridge",
    name: "North Ridge (Massif)",
    bounds: [-80, 35, 80, 120],
    center: [0, 45, 80],
    description:
      "A broad massif with rolling snow slopes and jagged rock summits. The cairn trail marker sits on a prominent ridge.",
  },
  {
    id: "frozen-lake",
    name: "Frozen Lake",
    bounds: [-19, -42, 9, -14],
    center: [-5, -0.5, -28],
    description:
      "A small frozen lake on the valley floor, south of the cabin. Provisional position — final siting with the cabin in milestone 2. The ice is a subtle blue-white.",
  },
  {
    id: "east-slope",
    name: "East Slope",
    bounds: [14, -50, 100, 60],
    center: [55, 25, 5],
    description:
      "The ski slope — the steep east wall of the V-valley, rolling rather than jagged. A half-buried, rusted ski lift pylon marks the abandoned lift line.",
  },
  {
    id: "west-slope",
    name: "West Slope (Forest)",
    bounds: [-100, -50, -14, 40],
    center: [-50, 15, -5],
    description:
      "Pine forest on the gentler west wall. The tree line sits at roughly Y ~ 16 (noisy edge). A narrow trail winds through.",
  },
];

export interface LandmarkRef {
  id: string;
  name: string;
  /** Position in the Blender scene [x, y, z] */
  position: [number, number, number];
  /** Y-axis rotation in degrees (as authored in Blender) */
  rotationY: number;
  scale: number;
  zone: string;
  /** What this landmark represents in the packing checklist */
  packingCategory: string;
}

export const LANDMARK_REFS: LandmarkRef[] = [
  {
    id: "cabin",
    name: "Log Cabin",
    position: [12, 2.7, -8],
    rotationY: 30,
    scale: 1.0,
    zone: "valley-floor",
    packingCategory: "Accommodation & indoor gear",
  },
  {
    id: "hot-chocolate",
    name: "Hot Chocolate Cup",
    position: [14.45, 3.73, -6.36],
    rotationY: 45,
    scale: 1.0,
    zone: "valley-floor",
    packingCategory: "Food & drinks",
  },
  {
    id: "cairn",
    name: "Trail Cairn",
    position: [-5, 20.8, 65],
    rotationY: 0,
    scale: 1.5,
    zone: "north-ridge",
    packingCategory: "Navigation & safety",
  },
  {
    id: "ski-pylon",
    name: "Ski Lift Pylon",
    position: [55, 31.5, 15],
    rotationY: -15,
    scale: 1.0,
    zone: "east-slope",
    packingCategory: "Ski & snowboard gear",
  },
];

// World bounds — used for camera clamping and fog tuning
export const WORLD_BOUNDS = {
  minX: -150,
  maxX: 150,
  minZ: -150,
  maxZ: 150,
  maxHeight: 90, // Highest peak Y (terrain currently reaches ~81)
  lakeLevel: -0.5, // Frozen lake surface Y
} as const;
