import { useRef, useState, useEffect } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { OrbitControls, Text, Sphere, Line } from '@react-three/drei'
import * as THREE from 'three'

interface NodeData {
  node_id: string
  node_type: string
  impact_score: number
  confidence: number
}

interface PathData {
  nodes: string[]
  weights: number[]
  total_impact: number
  hop_count: number
}

interface RippleData {
  impact_nodes: NodeData[]
  propagation_paths: PathData[]
  overall_impact: number
}

interface NodeProps {
  position: [number, number, number]
  data: NodeData
  onClick: () => void
  isSelected: boolean
}

const Node = ({ position, data, onClick, isSelected }: NodeProps) => {
  const meshRef = useRef<THREE.Mesh>(null)
  const [hovered, setHovered] = useState(false)

  // Determine color based on impact
  const getColor = () => {
    const impact = data.impact_score
    if (impact > 0.3) return '#22c55e' // Green for positive
    if (impact > 0) return '#86efac' // Light green
    if (impact > -0.3) return '#f97316' // Orange for slight negative
    return '#ef4444' // Red for negative
  }

  // Determine size based on confidence
  const size = 0.5 + data.confidence * 0.5

  // Pulsing animation for selected nodes
  useFrame((state) => {
    if (meshRef.current) {
      if (isSelected || hovered) {
        meshRef.current.scale.x = 1 + Math.sin(state.clock.elapsedTime * 3) * 0.1
        meshRef.current.scale.y = 1 + Math.sin(state.clock.elapsedTime * 3) * 0.1
        meshRef.current.scale.z = 1 + Math.sin(state.clock.elapsedTime * 3) * 0.1
      } else {
        meshRef.current.scale.x = 1
        meshRef.current.scale.y = 1
        meshRef.current.scale.z = 1
      }
    }
  })

  return (
    <group position={position}>
      <Sphere
        ref={meshRef}
        args={[size, 32, 32]}
        onClick={onClick}
        onPointerOver={() => setHovered(true)}
        onPointerOut={() => setHovered(false)}
      >
        <meshStandardMaterial
          color={getColor()}
          emissive={getColor()}
          emissiveIntensity={isSelected ? 0.5 : hovered ? 0.2 : 0}
          roughness={0.2}
          metalness={0.8}
        />
      </Sphere>
      <Text
        position={[0, size + 0.2, 0]}
        fontSize={0.3}
        color="white"
        anchorX="center"
        anchorY="middle"
      >
        {data.node_id}
      </Text>
      <Text
        position={[0, -(size + 0.2), 0]}
        fontSize={0.2}
        color="#94a3b8"
        anchorX="center"
        anchorY="middle"
      >
        {data.impact_score > 0 ? '+' : ''}
        {data.impact_score.toFixed(2)}
      </Text>
    </group>
  )
}

interface PathProps {
  points: [number, number, number][]
  color: string
}

const Path = ({ points, color }: PathProps) => {
  const lineRef = useRef<any>(null)

  // Animate the path
  useFrame((state) => {
    if (lineRef.current) {
      const material = lineRef.current.material
      if (Array.isArray(material)) {
        material[0].opacity = 0.7 + Math.sin(state.clock.elapsedTime) * 0.3
      } else {
        material.opacity = 0.7 + Math.sin(state.clock.elapsedTime) * 0.3
      }
    }
  })

  return (
    <Line
      ref={lineRef}
      points={points}
      color={color}
      lineWidth={2}
      dashed={false}
      opacity={0.7}
      transparent
    />
  )
}

interface VisualizationProps {
  data: RippleData
}

const Scene = ({ data }: VisualizationProps) => {
  const [selectedNode, setSelectedNode] = useState<string | null>(null)
  const { camera } = useThree()

  // Position nodes in a spherical layout
  const nodePositions = data.impact_nodes.map((node, index) => {
    const radius = 5 + Math.abs(node.impact_score) * 3
    const angle = (index / data.impact_nodes.length) * Math.PI * 2
    const height = node.impact_score * 2

    return [
      Math.cos(angle) * radius,
      height,
      Math.sin(angle) * radius,
    ] as [number, number, number]
  })

  // Create path points based on propagation paths
  const paths = data.propagation_paths.flatMap((path) => {
    const pathPoints: [number, number, number][] = []
    path.nodes.forEach((nodeName, i) => {
      const nodeIndex = data.impact_nodes.findIndex((n) => n.node_id === nodeName)
      if (nodeIndex !== -1 && i < path.nodes.length - 1) {
        const nextNodeIndex = data.impact_nodes.findIndex(
          (n) => n.node_id === path.nodes[i + 1]
        )
        if (nextNodeIndex !== -1) {
          pathPoints.push(nodePositions[nodeIndex])
          pathPoints.push(nodePositions[nextNodeIndex])
        }
      }
    })
    return pathPoints.length > 0
      ? [{ points: pathPoints, color: path.total_impact > 0 ? '#22c55e' : '#ef4444' }]
      : []
  })

  // Reset camera position
  useEffect(() => {
    camera.position.set(10, 10, 10)
    camera.lookAt(0, 0, 0)
  }, [camera])

  return (
    <>
      <ambientLight intensity={0.5} />
      <pointLight position={[10, 10, 10]} intensity={1} />
      <pointLight position={[-10, -10, -10]} intensity={0.5} />

      {/* Center sphere representing overall impact */}
      <Sphere args={[1, 32, 32]} position={[0, 0, 0]}>
        <meshStandardMaterial
          color={data.overall_impact > 0 ? '#3b82f6' : '#ef4444'}
          emissive={data.overall_impact > 0 ? '#3b82f6' : '#ef4444'}
          emissiveIntensity={0.3}
          transparent
          opacity={0.5}
        />
      </Sphere>
      <Text position={[0, 1.5, 0]} fontSize={0.4} color="white" anchorX="center">
        Overall: {data.overall_impact > 0 ? '+' : ''}
        {data.overall_impact.toFixed(2)}
      </Text>

      {/* Render nodes */}
      {data.impact_nodes.map((node, index) => (
        <Node
          key={node.node_id}
          position={nodePositions[index]}
          data={node}
          onClick={() => setSelectedNode(node.node_id)}
          isSelected={selectedNode === node.node_id}
        />
      ))}

      {/* Render paths */}
      {paths.map((path, index) => (
        <Path key={index} points={path.points} color={path.color} />
      ))}

      <OrbitControls
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        maxDistance={50}
        minDistance={5}
      />
    </>
  )
}

const RippleVisualization = ({ data }: { data: any }) => {
  return (
    <div className="w-full h-[500px] border border-gray-200 rounded-lg overflow-hidden">
      <Canvas
        camera={{ position: [15, 15, 15], fov: 50 }}
        style={{ background: '#0f172a' }}
      >
        <Scene data={data} />
      </Canvas>
    </div>
  )
}

export default RippleVisualization