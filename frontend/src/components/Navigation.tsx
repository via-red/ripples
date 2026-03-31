import { Layout, Menu } from 'antd'
import {
  DashboardOutlined,
  RadarChartOutlined,
  ShareAltOutlined,
  BarChartOutlined,
  FilterOutlined,
  SettingOutlined,
} from '@ant-design/icons'
import { useNavigate, useLocation } from 'react-router-dom'

const { Sider } = Layout

const Navigation = () => {
  const navigate = useNavigate()
  const location = useLocation()

  const menuItems = [
    {
      key: '/',
      icon: <DashboardOutlined />,
      label: '仪表板',
    },
    {
      key: '/analyzer',
      icon: <RadarChartOutlined />,
      label: '涟漪分析',
    },
    {
      key: '/knowledge-graph',
      icon: <ShareAltOutlined />,
      label: '知识图谱',
    },
    {
      key: '/events',
      icon: <BarChartOutlined />,
      label: '事件探索',
    },
    {
      key: '/screener',
      icon: <FilterOutlined />,
      label: '股票筛选',
    },
    {
      key: '/settings',
      icon: <SettingOutlined />,
      label: '设置',
    },
  ]

  return (
    <Sider
      width={200}
      className="shadow-lg"
      theme="light"
      breakpoint="lg"
      collapsedWidth="0"
    >
      <div className="h-16 flex items-center justify-center border-b">
        <div className="text-xl font-bold text-blue-600">Ripples</div>
      </div>
      <Menu
        mode="inline"
        selectedKeys={[location.pathname]}
        style={{ height: 'calc(100% - 64px)', borderRight: 0 }}
        items={menuItems}
        onClick={({ key }) => navigate(key)}
      />
    </Sider>
  )
}

export default Navigation