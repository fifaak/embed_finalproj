"use client"

import { useEffect, useMemo, useRef, useState, type ComponentRef, type MutableRefObject } from "react"
import * as THREE from "three"
import { Canvas, useFrame } from "@react-three/fiber"
import {
  CameraControls,
  Environment,
  Float,
  Lightformer,
  Line,
  RoundedBox,
  SoftShadows,
} from "@react-three/drei"
import { Bloom, EffectComposer, N8AO, ToneMapping } from "@react-three/postprocessing"
import { ToneMappingMode } from "postprocessing"
import { Camera, RotateCcw, Sparkles } from "lucide-react"
import { useTheme } from "next-themes"
import { Button } from "@/components/ui/button"
import { CLASS_META, co2Level, fmtNum } from "@/lib/format"
import type { LiveSnapshot } from "@/lib/types"

type CamPreset = "overview" | "bed" | "hub"
type Vec3 = [number, number, number]
type Controls = ComponentRef<typeof CameraControls>

const PRESETS: Record<CamPreset, { pos: Vec3; target: Vec3; label: string }> = {
  overview: { pos: [5.6, 4.6, 6.6], target: [-0.1, 0.9, -0.5], label: "มุมรวม" },
  bed: { pos: [1.2, 2.6, 2.6], target: [-1.6, 0.6, -0.9], label: "โฟกัสเตียง" },
  hub: { pos: [2.4, 1.85, 0.4], target: [0.95, 0.85, -1.6], label: "โฟกัสบอร์ด" },
}

// World anchors
const HUB: Vec3 = [0.95, 0.8, -1.6]
const BED_CENTER: Vec3 = [-1.62, 0.62, -0.85]
const CLOUD_DISCORD: Vec3 = [-0.9, 3.45, -1.3]
const CLOUD_TS: Vec3 = [1.75, 3.5, -1.5]

function palette(dark: boolean) {
  return dark
    ? {
        bg: "#0b1220",
        floor: "#232b3d",
        wall: "#1b2333",
        wallSide: "#161d2b",
        trim: "#2a3347",
        oak: "#5b4a3c",
        oakDark: "#4a3c31",
        linen: "#e5e7eb",
        duvet: "#3b5b8f",
        rug: "#2b3448",
        white: "#2c3649",
        metal: "#7c8799",
        chair: "#6d74d8",
        cloud: "#3a4660",
        sky: "#1e3a5f",
      }
    : {
        bg: "#e6eef8",
        floor: "#eadfcd",
        wall: "#f7f5f0",
        wallSide: "#efebe4",
        trim: "#e3ddd2",
        oak: "#dcc5a5",
        oakDark: "#cdb08b",
        linen: "#ffffff",
        duvet: "#c7dbf1",
        rug: "#f5ecdf",
        white: "#fbfbfa",
        metal: "#b7bfca",
        chair: "#aeb6f7",
        cloud: "#ffffff",
        sky: "#dbeafe",
      }
}

const LABEL_ANCHORS: Record<"hub" | "bed" | "discord" | "ts", Vec3> = {
  hub: [HUB[0], HUB[1] + 0.62, HUB[2]],
  bed: [BED_CENTER[0], 1.25, BED_CENTER[2] + 0.55],
  discord: [CLOUD_DISCORD[0], CLOUD_DISCORD[1] + 0.48, CLOUD_DISCORD[2]],
  ts: [CLOUD_TS[0], CLOUD_TS[1] + 0.48, CLOUD_TS[2]],
}

export function Room3DVisualizer({ live }: { live: LiveSnapshot }) {
  const { resolvedTheme } = useTheme()
  const dark = resolvedTheme === "dark"
  const labelRefs = useRef<Record<string, HTMLDivElement | null>>({})
  const node0 = live.nodes[0]
  const nodeOnline = node0?.status === "online"
  const soundCls = node0?.sound?.label ?? "ambient"
  const co2Badge = co2Level(live.env.co2_ppm)
  const [preset, setPreset] = useState<CamPreset>("overview")
  const controlsRef = useRef<Controls | null>(null)
  const liveRef = useRef(live)

  useEffect(() => {
    liveRef.current = live
  }, [live])

  function applyPreset(p: CamPreset) {
    setPreset(p)
    const { pos, target } = PRESETS[p]
    controlsRef.current?.setLookAt(...pos, ...target, true)
  }

  const node = live.nodes[0]
  const online = node?.status === "online"

  return (
    <div className="relative flex h-full min-h-[calc(100vh-165px)] flex-col overflow-hidden rounded-xl border bg-card shadow-xs">
      {/* Floating top controls */}
      <div className="pointer-events-none absolute inset-x-0 top-0 z-20 flex items-center justify-between gap-2 px-4 py-3">
        <span className="pointer-events-auto flex items-center gap-1.5 rounded-full border bg-background/85 px-2.5 py-1 text-xs font-medium backdrop-blur">
          <Sparkles className="size-3.5 text-primary" />
          SleepGuardian 3D
          <span className={`ml-0.5 size-1.5 rounded-full ${online ? "bg-good" : "bg-warning"}`} />
        </span>

        <div className="pointer-events-auto flex items-center gap-1 rounded-full border bg-background/85 p-0.5 backdrop-blur">
          {(Object.keys(PRESETS) as CamPreset[]).map((k) => (
            <button
              key={k}
              type="button"
              onClick={() => applyPreset(k)}
              className={`flex items-center gap-1 rounded-full px-2.5 py-1 text-[11px] font-medium transition-colors ${
                preset === k ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              {k === "overview" && <Camera className="size-3" />}
              {PRESETS[k].label}
            </button>
          ))}
          <Button size="icon" variant="ghost" className="size-6 rounded-full" title="รีเซ็ตมุมกล้อง" onClick={() => applyPreset("overview")}>
            <RotateCcw className="size-3" />
          </Button>
        </div>
      </div>

      {/* R3F canvas + React 19-safe projected 3D labels */}
      <div className="relative min-h-[520px] w-full flex-1 overflow-hidden">
        <div className="absolute inset-0 cursor-grab active:cursor-grabbing">
          <Canvas
            shadows
            dpr={[1, 2]}
            camera={{ position: PRESETS.overview.pos, fov: 30, near: 0.1, far: 60 }}
            gl={{ antialias: false, powerPreference: "high-performance" }}
          >
            <Scene live={live} liveRef={liveRef} dark={dark} controlsRef={controlsRef} labelRefs={labelRefs} />
          </Canvas>
        </div>
        <div className="pointer-events-none absolute inset-0 z-10 overflow-hidden">
          <div
            ref={(el) => { labelRefs.current.hub = el }}
            className="absolute left-0 top-0 whitespace-nowrap rounded-lg border bg-background/90 px-2.5 py-1.5 text-[11px] shadow-sm backdrop-blur-md"
            style={{ opacity: 0 }}
          >
            <div className="flex items-center gap-1.5 font-semibold">
              <span className={`size-2 rounded-full ${nodeOnline ? "bg-sky-500" : "bg-slate-400"}`} />
              ESP32-S3 · {nodeOnline ? CLASS_META[soundCls].label : "ออฟไลน์"}
            </div>
            <div className="tabular text-[10px] text-muted-foreground">
              {nodeOnline && node0?.sound ? `${node0.sound.rms_dbfs.toFixed(1)} dBFS` : "รอสัญญาณ"} · ธง {live.system.flag.angle ?? 0}°
            </div>
          </div>

          <div
            ref={(el) => { labelRefs.current.bed = el }}
            className="absolute left-0 top-0 whitespace-nowrap rounded-lg border bg-background/90 px-2.5 py-1.5 text-[11px] shadow-sm backdrop-blur-md"
            style={{ opacity: 0 }}
          >
            <div className="flex items-center gap-1.5 font-semibold">
              <span className={`size-2 rounded-full ${node0?.presence ? "bg-emerald-500" : "bg-slate-400"}`} />
              {node0?.presence ? "โซนเตียง · พบคน" : "โซนเตียง · ว่าง"}
            </div>
            <div className="tabular text-[10px] text-muted-foreground">
              IMU {node0?.motion?.motion_count_1m ?? 0}/น. · อากาศ {co2Badge.label}
            </div>
          </div>

          <div
            ref={(el) => { labelRefs.current.discord = el }}
            className="absolute left-0 top-0 whitespace-nowrap rounded-full border bg-background/90 px-2.5 py-1 text-[10px] font-medium shadow-sm backdrop-blur-md"
            style={{ opacity: 0 }}
          >
            Discord · ส่งแล้ว {fmtNum(live.system.cloud_sent?.telegram ?? 0)}
          </div>

          <div
            ref={(el) => { labelRefs.current.ts = el }}
            className="absolute left-0 top-0 whitespace-nowrap rounded-full border bg-background/90 px-2.5 py-1 text-[10px] font-medium shadow-sm backdrop-blur-md"
            style={{ opacity: 0 }}
          >
            ThingSpeak · ส่งแล้ว {fmtNum(live.system.cloud_sent?.thingspeak ?? 0)}
          </div>
        </div>
      </div>

      {/* Legend */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-t bg-muted/25 px-4 py-2 text-[11px] text-muted-foreground">
        <div className="flex flex-wrap items-center gap-3">
          <span className="flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-sky-500" /> คลื่นเสียง INMP441
          </span>
          <span className="flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-emerald-500" /> เรดาร์ / IMU ตรวจจับคน
          </span>
          <span className="flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-indigo-500" /> ส่งข้อมูลขึ้น Discord / ThingSpeak
          </span>
          <span className="flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-rose-500" /> ธง SG90 ({live.system.flag.angle ?? 0}°)
          </span>
        </div>
        <span className="text-[10px]">ลากเพื่อหมุน · เลื่อนล้อเมาส์เพื่อซูม</span>
      </div>
    </div>
  )
}

/* ========================================================================== */
/* Scene                                                                      */
/* ========================================================================== */

function Scene({
  live,
  liveRef,
  dark,
  controlsRef,
  labelRefs,
}: {
  live: LiveSnapshot
  liveRef: MutableRefObject<LiveSnapshot>
  dark: boolean
  controlsRef: MutableRefObject<Controls | null>
  labelRefs: MutableRefObject<Record<string, HTMLDivElement | null>>
}) {
  const C = palette(dark)

  useEffect(() => {
    const { pos, target } = PRESETS.overview
    controlsRef.current?.setLookAt(...pos, ...target, false)
  }, [controlsRef])

  const node = live.nodes[0]
  const online = node?.status === "online"
  const soundClass = node?.sound?.label ?? "ambient"
  const co2 = co2Level(live.env.co2_ppm)

  return (
    <>
      <color attach="background" args={[C.bg]} />
      <SoftShadows size={22} samples={12} focus={0.6} />

      {/* Lighting */}
      <ambientLight intensity={dark ? 0.25 : 0.4} />
      <directionalLight
        castShadow
        position={[4.5, 7.5, 5.5]}
        intensity={dark ? 1.3 : 2.1}
        color={dark ? "#dbeafe" : "#fff7ed"}
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
        shadow-camera-left={-5}
        shadow-camera-right={5}
        shadow-camera-top={5}
        shadow-camera-bottom={-5}
        shadow-camera-near={1}
        shadow-camera-far={20}
      />
      <Environment resolution={256} frames={1} environmentIntensity={dark ? 0.35 : 0.65}>
        <Lightformer intensity={2} position={[0, 6, 0]} rotation-x={Math.PI / 2} scale={[12, 12, 1]} />
        <Lightformer intensity={1.2} position={[6, 2, 4]} rotation-y={-Math.PI / 3} scale={[6, 4, 1]} color="#fff4e0" />
        <Lightformer intensity={0.8} position={[-6, 2, 2]} rotation-y={Math.PI / 3} scale={[6, 4, 1]} color="#dbeafe" />
      </Environment>

      <CameraControls
        ref={controlsRef}
        makeDefault
        minDistance={3}
        maxDistance={13}
        minPolarAngle={0.25}
        maxPolarAngle={Math.PI * 0.46}
        truckSpeed={0}
        smoothTime={0.35}
      />

      <group position={[0, 0, 0]}>
        <RoomShell C={C} liveRef={liveRef} dark={dark} />
        <Bed C={C} liveRef={liveRef} />
        <Nightstand C={C} liveRef={liveRef} />
        <Desk C={C} />
        <Hub liveRef={liveRef} />
        <Chair C={C} />
        <Plant position={[-2.05, 0, 0.95]} scale={1.35} />
        <SensorFx liveRef={liveRef} />
        <CloudLink C={C} liveRef={liveRef} from={HUB} to={CLOUD_DISCORD} color="#6366f1" speed={0.32} />
        <CloudLink C={C} liveRef={liveRef} from={HUB} to={CLOUD_TS} color="#0ea5e9" speed={0.4} offset={0.5} />
      </group>

      {/* React 19-safe 3D -> 2D label projector (no drei <Html> createRoot) */}
      <LabelProjector labelRefs={labelRefs} />

      <EffectComposer multisampling={4}>
        <N8AO halfRes quality="medium" aoRadius={0.6} distanceFalloff={0.8} intensity={dark ? 2.2 : 2.8} />
        <Bloom mipmapBlur luminanceThreshold={1} intensity={0.55} />
        <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      </EffectComposer>
    </>
  )
}

function LabelProjector({ labelRefs }: { labelRefs: MutableRefObject<Record<string, HTMLDivElement | null>> }) {
  const vec = useMemo(() => new THREE.Vector3(), [])
  useFrame(({ camera, size }) => {
    for (const [k, pos] of Object.entries(LABEL_ANCHORS)) {
      const el = labelRefs.current[k]
      if (!el) continue
      vec.set(pos[0], pos[1], pos[2]).project(camera)
      if (vec.z > 1) {
        el.style.opacity = "0"
      } else {
        const x = (vec.x * 0.5 + 0.5) * size.width
        const y = (-vec.y * 0.5 + 0.5) * size.height
        el.style.opacity = "1"
        el.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) translate(-50%, -50%)`
      }
    }
  })
  return null
}

/* ========================================================================== */
/* Room Shell                                                                 */
/* ========================================================================== */

type Pal = ReturnType<typeof palette>

function Box({
  args,
  position,
  color,
  radius = 0.02,
  rotation,
  roughness = 0.8,
  metalness = 0,
  cast = true,
  receive = true,
}: {
  args: Vec3
  position: Vec3
  color: string
  radius?: number
  rotation?: Vec3
  roughness?: number
  metalness?: number
  cast?: boolean
  receive?: boolean
}) {
  return (
    <RoundedBox args={args} radius={radius} smoothness={4} position={position} rotation={rotation} castShadow={cast} receiveShadow={receive}>
      <meshStandardMaterial color={color} roughness={roughness} metalness={metalness} />
    </RoundedBox>
  )
}

function RoomShell({ C, liveRef, dark }: { C: Pal; liveRef: MutableRefObject<LiveSnapshot>; dark: boolean }) {
  const glassRef = useRef<THREE.MeshStandardMaterial>(null)

  useFrame(() => {
    const lux = liveRef.current.env.lux ?? 0
    if (glassRef.current) glassRef.current.emissiveIntensity = (dark ? 0.25 : 0.35) + Math.min(1, lux / 300) * 0.8
  })

  return (
    <group>
      {/* Floor slab (thick diorama base) */}
      <Box args={[5, 0.18, 4]} position={[0, -0.09, 0]} color={C.floor} radius={0.03} cast={false} />
      {/* Floor planks */}
      {Array.from({ length: 9 }).map((_, i) => (
        <mesh key={i} position={[-2.5 + 0.55 * (i + 1), 0.002, 0]} rotation-x={-Math.PI / 2} receiveShadow>
          <planeGeometry args={[0.006, 3.96]} />
          <meshStandardMaterial color={C.trim} roughness={1} />
        </mesh>
      ))}

      {/* Walls */}
      <Box args={[5, 2.6, 0.14]} position={[0, 1.3, -1.93]} color={C.wall} radius={0.02} roughness={0.95} />
      <Box args={[0.14, 2.6, 4]} position={[-2.43, 1.3, 0]} color={C.wallSide} radius={0.02} roughness={0.95} />
      {/* Baseboards */}
      <Box args={[4.86, 0.09, 0.03]} position={[0.07, 0.045, -1.845]} color={C.trim} radius={0.005} />
      <Box args={[0.03, 0.09, 3.86]} position={[-2.345, 0.045, 0.07]} color={C.trim} radius={0.005} />

      {/* Window above desk */}
      <group position={[1.15, 1.62, -1.85]}>
        <Box args={[1.5, 1.1, 0.06]} position={[0, 0, 0]} color={dark ? "#334155" : "#ffffff"} radius={0.015} />
        <mesh position={[0, 0, 0.032]}>
          <planeGeometry args={[1.36, 0.96]} />
          <meshStandardMaterial ref={glassRef} color={C.sky} emissive={dark ? "#1d4ed8" : "#fde68a"} emissiveIntensity={0.4} roughness={0.15} />
        </mesh>
        <Box args={[0.035, 0.96, 0.04]} position={[0, 0, 0.04]} color={dark ? "#475569" : "#ffffff"} radius={0.006} />
        <Box args={[1.36, 0.035, 0.04]} position={[0, 0.05, 0.04]} color={dark ? "#475569" : "#ffffff"} radius={0.006} />
        <Box args={[1.66, 0.05, 0.16]} position={[0, -0.58, 0.06]} color={dark ? "#475569" : "#ffffff"} radius={0.01} />
      </group>
      {/* Curtains */}
      <Box args={[0.22, 1.55, 0.06]} position={[0.22, 1.45, -1.8]} color={dark ? "#3f4a63" : "#efe7da"} radius={0.03} />
      <Box args={[0.22, 1.55, 0.06]} position={[2.08, 1.45, -1.8]} color={dark ? "#3f4a63" : "#efe7da"} radius={0.03} />

      {/* Poster above bed */}
      <group position={[-1.62, 1.7, -1.85]}>
        <Box args={[0.62, 0.8, 0.03]} position={[0, 0, 0]} color={dark ? "#475569" : "#2f2a26"} radius={0.006} />
        <mesh position={[0, 0, 0.017]}>
          <planeGeometry args={[0.54, 0.72]} />
          <meshStandardMaterial color={dark ? "#1e293b" : "#f3efe7"} />
        </mesh>
        <mesh position={[0, 0.08, 0.019]}>
          <circleGeometry args={[0.14, 32]} />
          <meshStandardMaterial color="#f59e0b" />
        </mesh>
        <mesh position={[0, -0.18, 0.019]}>
          <planeGeometry args={[0.4, 0.14]} />
          <meshStandardMaterial color={dark ? "#3b82f6" : "#93c5fd"} />
        </mesh>
      </group>

      {/* Wall shelf with books (left wall) */}
      <group position={[-2.24, 1.55, 0.55]}>
        <Box args={[0.24, 0.035, 1.0]} position={[0, 0, 0]} color={C.oak} radius={0.008} />
        {[
          ["#7c9cbf", 0.26, -0.38],
          ["#d9a679", 0.22, -0.31],
          ["#a3b18a", 0.28, -0.24],
          ["#c9a3c4", 0.2, -0.17],
          ["#e5c07b", 0.24, -0.1],
        ].map(([c, h, z], i) => (
          <Box key={i} args={[0.16, h as number, 0.055]} position={[0, 0.0175 + (h as number) / 2, z as number]} color={c as string} radius={0.006} />
        ))}
        <mesh position={[0, 0.1, 0.25]} castShadow>
          <sphereGeometry args={[0.08, 24, 24]} />
          <meshStandardMaterial color={dark ? "#94a3b8" : "#e2e8f0"} roughness={0.4} />
        </mesh>
      </group>

      {/* Rug */}
      <mesh position={[0.15, 0.006, 0.55]} scale={[1.35, 1, 0.85]} receiveShadow>
        <cylinderGeometry args={[0.8, 0.8, 0.012, 64]} />
        <meshStandardMaterial color={C.rug} roughness={1} />
      </mesh>
    </group>
  )
}

/* ========================================================================== */
/* Furniture                                                                  */
/* ========================================================================== */

function Bed({ C, liveRef }: { C: Pal; liveRef: MutableRefObject<LiveSnapshot> }) {
  const occMat = useRef<THREE.MeshPhysicalMaterial>(null)
  const occSmooth = useRef(0)

  useFrame((state) => {
    const n = liveRef.current.nodes[0]
    const presence = Boolean(n?.presence)
    const motion = n?.motion?.motion_count_1m ?? 0
    const target = presence ? 0.55 : motion > 0 ? 0.32 : 0
    occSmooth.current += (target - occSmooth.current) * 0.06
    if (occMat.current) {
      const col = presence ? "#22c55e" : "#f59e0b"
      occMat.current.opacity = occSmooth.current
      occMat.current.color.set(col)
      occMat.current.emissive.set(col)
      occMat.current.emissiveIntensity = 0.35 + Math.sin(state.clock.elapsedTime * 2.6) * 0.12
    }
  })

  return (
    <group position={[-1.62, 0, -0.75]}>
      {/* Platform */}
      <Box args={[1.5, 0.3, 2.22]} position={[0, 0.15, 0]} color={C.oak} radius={0.035} roughness={0.7} />
      {/* Headboard */}
      <Box args={[1.56, 0.95, 0.1]} position={[0, 0.5, -1.08]} color={C.oakDark} radius={0.035} roughness={0.7} />
      {/* Mattress */}
      <Box args={[1.4, 0.22, 2.06]} position={[0, 0.41, 0.03]} color={C.linen} radius={0.07} roughness={0.92} />
      {/* Duvet with folded top edge */}
      <Box args={[1.46, 0.08, 1.45]} position={[0, 0.54, 0.35]} color={C.duvet} radius={0.04} roughness={0.9} />
      <Box args={[1.47, 0.09, 0.2]} position={[0, 0.575, -0.32]} color={C.linen} radius={0.045} roughness={0.9} />
      {/* Pillows */}
      <Box args={[0.6, 0.13, 0.38]} position={[-0.34, 0.58, -0.78]} rotation={[0.12, 0, 0]} color={C.linen} radius={0.06} roughness={0.95} />
      <Box args={[0.6, 0.13, 0.38]} position={[0.34, 0.58, -0.78]} rotation={[0.12, 0, 0]} color={C.linen} radius={0.06} roughness={0.95} />
      {/* Occupant silhouette */}
      <group position={[0, 0.62, 0]}>
        <mesh position={[0, 0.06, -0.62]}>
          <sphereGeometry args={[0.13, 32, 32]} />
          <meshPhysicalMaterial ref={occMat} transparent opacity={0} roughness={0.3} depthWrite={false} />
        </mesh>
        <OccBody matRef={occMat} />
      </group>
    </group>
  )
}

function OccBody({ matRef }: { matRef: MutableRefObject<THREE.MeshPhysicalMaterial | null> }) {
  const ref = useRef<THREE.Mesh>(null)
  useFrame(() => {
    if (ref.current && matRef.current) ref.current.material = matRef.current
  })
  return (
    <mesh ref={ref} position={[0, 0.02, 0.12]} rotation-x={Math.PI / 2}>
      <capsuleGeometry args={[0.17, 0.75, 12, 24]} />
      <meshBasicMaterial transparent opacity={0} />
    </mesh>
  )
}

function Nightstand({ C, liveRef }: { C: Pal; liveRef: MutableRefObject<LiveSnapshot> }) {
  const shadeRef = useRef<THREE.MeshStandardMaterial>(null)
  const lightRef = useRef<THREE.PointLight>(null)

  useFrame(() => {
    const lux = liveRef.current.env.lux
    const dim = lux == null || lux < 30
    if (shadeRef.current) shadeRef.current.emissiveIntensity = dim ? 2.2 : 0.5
    if (lightRef.current) lightRef.current.intensity = dim ? 1.4 : 0.3
  })

  return (
    <group position={[-0.5, 0, -1.55]}>
      <Box args={[0.5, 0.52, 0.44]} position={[0, 0.26, 0]} color={C.oak} radius={0.025} roughness={0.7} />
      <Box args={[0.42, 0.012, 0.012]} position={[0, 0.3, 0.222]} color={C.oakDark} radius={0.004} />
      <Box args={[0.08, 0.02, 0.012]} position={[0, 0.39, 0.224]} color={C.oakDark} radius={0.004} />
      {/* Lamp */}
      <mesh position={[0.06, 0.54, -0.04]} castShadow>
        <cylinderGeometry args={[0.07, 0.08, 0.03, 32]} />
        <meshStandardMaterial color="#d6d3d1" roughness={0.4} />
      </mesh>
      <mesh position={[0.06, 0.66, -0.04]} castShadow>
        <cylinderGeometry args={[0.012, 0.012, 0.22, 16]} />
        <meshStandardMaterial color="#a8a29e" metalness={0.6} roughness={0.3} />
      </mesh>
      <mesh position={[0.06, 0.8, -0.04]} castShadow>
        <cylinderGeometry args={[0.07, 0.12, 0.14, 32, 1, true]} />
        <meshStandardMaterial ref={shadeRef} color="#fff3d6" emissive="#ffd38a" emissiveIntensity={1} side={THREE.DoubleSide} toneMapped={false} />
      </mesh>
      <pointLight ref={lightRef} position={[0.06, 0.78, -0.04]} distance={2.2} decay={2} color="#ffcf8a" />
      {/* Book */}
      <Box args={[0.18, 0.03, 0.13]} position={[-0.12, 0.535, 0.06]} rotation={[0, 0.3, 0]} color="#7c9cbf" radius={0.005} />
    </group>
  )
}

function Desk({ C }: { C: Pal }) {
  return (
    <group position={[1.15, 0, -1.5]}>
      <Box args={[1.7, 0.05, 0.72]} position={[0, 0.75, 0]} color={C.white} radius={0.015} roughness={0.45} />
      {/* Oak trestle legs */}
      {[-0.76, 0.76].map((x) => (
        <group key={x} position={[x, 0, 0]}>
          <Box args={[0.04, 0.73, 0.04]} position={[0, 0.365, -0.28]} color={C.oak} radius={0.012} />
          <Box args={[0.04, 0.73, 0.04]} position={[0, 0.365, 0.28]} color={C.oak} radius={0.012} />
          <Box args={[0.04, 0.04, 0.6]} position={[0, 0.12, 0]} color={C.oak} radius={0.012} />
        </group>
      ))}
      {/* Laptop */}
      <group position={[0.45, 0.775, 0.02]} rotation={[0, -0.25, 0]}>
        <Box args={[0.44, 0.016, 0.3]} position={[0, 0.008, 0]} color="#d4d9e1" radius={0.006} roughness={0.3} metalness={0.6} />
        <group position={[0, 0.016, -0.15]} rotation={[-0.25, 0, 0]}>
          <Box args={[0.44, 0.3, 0.012]} position={[0, 0.15, 0]} color="#d4d9e1" radius={0.006} roughness={0.3} metalness={0.6} />
          <mesh position={[0, 0.15, 0.0065]}>
            <planeGeometry args={[0.4, 0.26]} />
            <meshStandardMaterial color="#0f172a" emissive="#60a5fa" emissiveIntensity={0.55} toneMapped={false} />
          </mesh>
        </group>
      </group>
      {/* Mug */}
      <mesh position={[0.05, 0.82, 0.2]} castShadow>
        <cylinderGeometry args={[0.04, 0.036, 0.09, 24]} />
        <meshStandardMaterial color="#f97316" roughness={0.5} />
      </mesh>
      <Plant position={[-0.68, 0.775, -0.15]} scale={0.55} />
      {/* Power strip */}
      <Box args={[0.36, 0.04, 0.1]} position={[0.1, 0.02, -0.15]} color={C.white} radius={0.01} />
    </group>
  )
}

function Chair({ C }: { C: Pal }) {
  return (
    <group position={[1.25, 0, -0.62]} rotation={[0, 0.25, 0]}>
      <Box args={[0.52, 0.08, 0.5]} position={[0, 0.47, 0]} color={C.chair} radius={0.035} roughness={0.85} />
      <Box args={[0.5, 0.52, 0.07]} position={[0, 0.8, 0.24]} rotation={[0.1, 0, 0]} color={C.chair} radius={0.035} roughness={0.85} />
      <mesh position={[0, 0.25, 0]} castShadow>
        <cylinderGeometry args={[0.028, 0.028, 0.42, 16]} />
        <meshStandardMaterial color={C.metal} metalness={0.7} roughness={0.3} />
      </mesh>
      {Array.from({ length: 5 }).map((_, i) => {
        const a = (i / 5) * Math.PI * 2
        return (
          <group key={i} rotation={[0, a, 0]}>
            <Box args={[0.03, 0.025, 0.28]} position={[0, 0.05, 0.14]} color={C.metal} radius={0.008} metalness={0.6} roughness={0.35} />
            <mesh position={[0, 0.025, 0.27]} castShadow>
              <sphereGeometry args={[0.025, 12, 12]} />
              <meshStandardMaterial color="#334155" />
            </mesh>
          </group>
        )
      })}
    </group>
  )
}

function Plant({ position, scale = 1 }: { position: Vec3; scale?: number }) {
  const leaves = useMemo(
    () =>
      Array.from({ length: 7 }).map((_, i) => {
        const a = (i / 7) * Math.PI * 2
        return { a, tilt: 0.5 + (i % 3) * 0.15, h: 0.28 + (i % 2) * 0.06 }
      }),
    []
  )
  return (
    <group position={position} scale={scale}>
      <mesh position={[0, 0.11, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[0.12, 0.095, 0.22, 32]} />
        <meshStandardMaterial color="#e7b494" roughness={0.75} />
      </mesh>
      <mesh position={[0, 0.215, 0]}>
        <cylinderGeometry args={[0.11, 0.11, 0.01, 32]} />
        <meshStandardMaterial color="#5b4636" roughness={1} />
      </mesh>
      {leaves.map(({ a, tilt, h }, i) => (
        <group key={i} position={[0, 0.22, 0]} rotation={[0, a, 0]}>
          <mesh position={[0, h / 2, 0.06]} rotation={[tilt, 0, 0]} castShadow>
            <capsuleGeometry args={[0.035, h, 6, 12]} />
            <meshStandardMaterial color={i % 2 ? "#4ade80" : "#22c55e"} roughness={0.6} />
          </mesh>
        </group>
      ))}
    </group>
  )
}

/* ========================================================================== */
/* ESP32-S3 Hub + SG90 Flag                                                   */
/* ========================================================================== */

function accentFor(live: LiveSnapshot): string {
  const n = live.nodes[0]
  if (!n || n.status !== "online" || n.muted) return "#94a3b8"
  const c = n.sound?.label ?? "ambient"
  return c === "talking_alarm" ? "#f43f5e" : c === "snore" ? "#8b5cf6" : "#0ea5e9"
}

function Hub({ liveRef }: { liveRef: MutableRefObject<LiveSnapshot> }) {
  const ledRef = useRef<THREE.MeshStandardMaterial>(null)
  const flagPivot = useRef<THREE.Group>(null)
  const flagMat = useRef<THREE.MeshStandardMaterial>(null)
  const flagSmooth = useRef(0)

  const flagGeo = useMemo(() => {
    const s = new THREE.Shape()
    s.moveTo(0, 0)
    s.lineTo(0.22, -0.035)
    s.lineTo(0.175, -0.085)
    s.lineTo(0.22, -0.14)
    s.lineTo(0, -0.16)
    s.closePath()
    return new THREE.ShapeGeometry(s)
  }, [])

  useFrame((state) => {
    const live = liveRef.current
    const accent = accentFor(live)
    const online = live.nodes[0]?.status === "online"
    if (ledRef.current) {
      ledRef.current.color.set(accent)
      ledRef.current.emissive.set(accent)
      ledRef.current.emissiveIntensity = online ? 2.6 + Math.sin(state.clock.elapsedTime * 3.2) * 0.8 : 0.6
    }
    const target = live.system.flag.state === "raised" ? 1 : 0
    flagSmooth.current += (target - flagSmooth.current) * 0.08
    if (flagPivot.current) flagPivot.current.rotation.z = -(1 - flagSmooth.current) * 1.22
    if (flagMat.current) {
      const up = flagSmooth.current > 0.35
      flagMat.current.color.set(up ? "#f43f5e" : "#94a3b8")
      flagMat.current.emissive.set(up ? "#e11d48" : "#000000")
      flagMat.current.emissiveIntensity = up ? 0.9 : 0
    }
  })

  const sensors: { p: Vec3; c: string }[] = [
    { p: [-0.2, 0, 0.05], c: "#6366f1" },
    { p: [-0.14, 0, 0.15], c: "#3b82f6" },
    { p: [0.0, 0, 0.16], c: "#10b981" },
    { p: [0.12, 0, 0.12], c: "#f59e0b" },
    { p: [-0.06, 0, -0.14], c: "#0ea5e9" },
  ]

  return (
    <group position={HUB}>
      {/* Breadboard */}
      <Box args={[0.5, 0.02, 0.38]} position={[-0.04, -0.015, 0]} color="#f8fafc" radius={0.006} roughness={0.6} />
      {/* ESP32-S3 module */}
      <Box args={[0.3, 0.045, 0.14]} position={[-0.06, 0.02, -0.02]} color="#1e293b" radius={0.01} roughness={0.35} metalness={0.3} />
      <Box args={[0.08, 0.012, 0.08]} position={[-0.1, 0.048, -0.02]} color="#94a3b8" radius={0.003} metalness={0.8} roughness={0.25} />
      {/* Status LED ring (KY-016) */}
      <mesh position={[0.04, 0.05, -0.02]} rotation-x={Math.PI / 2}>
        <torusGeometry args={[0.03, 0.008, 12, 32]} />
        <meshStandardMaterial ref={ledRef} color="#0ea5e9" emissive="#0ea5e9" emissiveIntensity={2} toneMapped={false} />
      </mesh>
      {/* Sensor modules */}
      {sensors.map((s, i) => (
        <group key={i} position={s.p}>
          <Box args={[0.06, 0.012, 0.045]} position={[0, 0.004, 0]} color="#1d4ed8" radius={0.003} />
          <mesh position={[0, 0.016, 0]}>
            <sphereGeometry args={[0.009, 12, 12]} />
            <meshStandardMaterial color={s.c} emissive={s.c} emissiveIntensity={2} toneMapped={false} />
          </mesh>
        </group>
      ))}
      {/* SG90 servo + flag */}
      <Box args={[0.06, 0.05, 0.03]} position={[0.16, 0.025, -0.08]} color="#2563eb" radius={0.006} />
      <group ref={flagPivot} position={[0.16, 0.055, -0.08]}>
        <mesh position={[0, 0.2, 0]} castShadow>
          <cylinderGeometry args={[0.006, 0.007, 0.4, 12]} />
          <meshStandardMaterial color="#e2e8f0" metalness={0.75} roughness={0.25} />
        </mesh>
        <mesh geometry={flagGeo} position={[0, 0.39, 0]} castShadow>
          <meshStandardMaterial ref={flagMat} color="#94a3b8" side={THREE.DoubleSide} roughness={0.5} />
        </mesh>
      </group>
    </group>
  )
}

/* ========================================================================== */
/* Sensor effects: sonar rings + mmWave cone                                   */
/* ========================================================================== */

function SensorFx({ liveRef }: { liveRef: MutableRefObject<LiveSnapshot> }) {
  const rings = useRef<(THREE.Mesh | null)[]>([])
  const ringMats = useRef<(THREE.MeshBasicMaterial | null)[]>([])
  const coneGroup = useRef<THREE.Group>(null)
  const coneMat = useRef<THREE.MeshBasicMaterial>(null)

  const coneLen = useMemo(() => new THREE.Vector3(...HUB).distanceTo(new THREE.Vector3(...BED_CENTER)), [])

  useEffect(() => {
    coneGroup.current?.lookAt(...BED_CENTER)
  }, [])

  useFrame((state) => {
    const t = state.clock.elapsedTime
    const live = liveRef.current
    const n = live.nodes[0]
    const online = n?.status === "online"
    const muted = Boolean(n?.muted)
    const rms = n?.sound?.rms_dbfs ?? -75
    const loud = online && !muted ? Math.max(0.25, Math.min(1, (rms + 85) / 58)) : 0.2
    const accent = accentFor(live)

    rings.current.forEach((m, i) => {
      const mat = ringMats.current[i]
      if (!m || !mat) return
      const phase = (t * (online ? 0.35 + loud * 0.3 : 0.12) + i / 3) % 1
      const s = 0.3 + phase * (1.4 + loud * 0.9)
      m.scale.set(s, s, 1)
      mat.color.set(accent)
      mat.opacity = (1 - phase) * (online ? 0.45 : 0.12)
    })

    if (coneMat.current) {
      const presence = Boolean(n?.presence)
      coneMat.current.color.set(presence ? "#22c55e" : "#38bdf8")
      coneMat.current.opacity = (presence ? 0.12 : online ? 0.06 : 0.02) + Math.sin(t * 2) * 0.015
    }
  })

  return (
    <group>
      {[0, 1, 2].map((i) => (
        <mesh
          key={i}
          ref={(el) => {
            rings.current[i] = el
          }}
          position={[HUB[0], 0.012, HUB[2] + 0.45]}
          rotation-x={-Math.PI / 2}
        >
          <ringGeometry args={[0.9, 0.95, 64]} />
          <meshBasicMaterial
            ref={(el) => {
              ringMats.current[i] = el
            }}
            transparent
            depthWrite={false}
            side={THREE.DoubleSide}
            toneMapped={false}
          />
        </mesh>
      ))}

      <group ref={coneGroup} position={HUB}>
        <mesh rotation-x={-Math.PI / 2} position={[0, 0, coneLen / 2]}>
          <coneGeometry args={[0.75, coneLen, 48, 1, true]} />
          <meshBasicMaterial ref={coneMat} transparent depthWrite={false} side={THREE.DoubleSide} toneMapped={false} />
        </mesh>
      </group>
    </group>
  )
}

/* ========================================================================== */
/* Floating clouds + animated data arcs                                        */
/* ========================================================================== */

function CloudLink({
  C,
  liveRef,
  from,
  to,
  color,
  speed,
  offset = 0,
}: {
  C: Pal
  liveRef: MutableRefObject<LiveSnapshot>
  from: Vec3
  to: Vec3
  color: string
  speed: number
  offset?: number
}) {
  const packet = useRef<THREE.Mesh>(null)
  const curve = useMemo(() => {
    const a = new THREE.Vector3(from[0], from[1] + 0.15, from[2])
    const b = new THREE.Vector3(to[0], to[1] - 0.2, to[2])
    const mid = a.clone().lerp(b, 0.5).add(new THREE.Vector3(0, 0.55, 0.6))
    return new THREE.QuadraticBezierCurve3(a, mid, b)
  }, [from, to])
  const points = useMemo(() => curve.getPoints(48), [curve])

  useFrame((state) => {
    const online = liveRef.current.nodes[0]?.status === "online"
    if (!packet.current) return
    packet.current.visible = online
    curve.getPoint((state.clock.elapsedTime * speed + offset) % 1, packet.current.position)
  })

  return (
    <group>
      <Line points={points} color={color} lineWidth={1.4} transparent opacity={0.45} dashed dashSize={0.06} gapSize={0.05} />
      <mesh ref={packet}>
        <sphereGeometry args={[0.035, 16, 16]} />
        <meshStandardMaterial color={color} emissive={color} emissiveIntensity={3} toneMapped={false} />
      </mesh>
      <Float speed={1.4} rotationIntensity={0.08} floatIntensity={0.35} floatingRange={[-0.05, 0.05]}>
        <group position={to}>
          {(
            [
              [0, 0, 0, 0.3],
              [-0.27, -0.06, 0.02, 0.22],
              [0.28, -0.05, -0.02, 0.23],
              [-0.11, 0.14, -0.02, 0.21],
              [0.13, 0.12, 0.04, 0.2],
              [0, -0.1, 0.12, 0.2],
            ] as [number, number, number, number][]
          ).map(([x, y, z, r], i) => (
            <mesh key={i} position={[x, y, z]}>
              <sphereGeometry args={[r, 32, 32]} />
              <meshStandardMaterial color={C.cloud} roughness={0.95} />
            </mesh>
          ))}
          {/* Badge icon on cloud */}
          <mesh position={[0, 0.02, 0.29]}>
            <circleGeometry args={[0.09, 32]} />
            <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.6} />
          </mesh>
        </group>
      </Float>
    </group>
  )
}
