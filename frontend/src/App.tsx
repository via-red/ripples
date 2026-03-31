import { Routes, Route } from 'react-router-dom'
import { Layout } from 'antd'
import Navigation from './components/Navigation'
import Dashboard from './pages/Dashboard'
import RippleAnalyzer from './pages/RippleAnalyzer'
import KnowledgeGraph from './pages/KnowledgeGraph'
import EventExplorer from './pages/EventExplorer'
import StockScreener from './pages/StockScreener'
import Settings from './pages/Settings'

const { Header, Content, Footer } = Layout

function App() {
  return (
    <Layout className="min-h-screen">
      <Navigation />
      <Layout>
        <Header className="bg-white shadow-sm z-10">
          <div className="flex items-center justify-between">
            <div className="text-xl font-bold text-gray-800">
              Ripples - 事件驱动智能投研平台
            </div>
            <div className="text-sm text-gray-500">
              基于多模态知识图谱政策事件驱动的智能投研
            </div>
          </div>
        </Header>
        <Content className="p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/analyzer" element={<RippleAnalyzer />} />
            <Route path="/knowledge-graph" element={<KnowledgeGraph />} />
            <Route path="/events" element={<EventExplorer />} />
            <Route path="/screener" element={<StockScreener />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </Content>
        <Footer className="text-center text-gray-500">
          Ripples ©{new Date().getFullYear()} - 事件驱动智能投研平台 v0.1.0
        </Footer>
      </Layout>
    </Layout>
  )
}

export default App