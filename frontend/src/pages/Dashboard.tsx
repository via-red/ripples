import { Row, Col, Card, Statistic, Progress, Table, Tag } from 'antd'
import {
  ArrowUpOutlined,
  ArrowDownOutlined,
  LineChartOutlined,
  DatabaseOutlined,
  ApiOutlined,
  TeamOutlined,
} from '@ant-design/icons'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

const data = [
  { name: 'Jan', impact: 65, events: 120 },
  { name: 'Feb', impact: 78, events: 150 },
  { name: 'Mar', impact: 90, events: 200 },
  { name: 'Apr', impact: 81, events: 180 },
  { name: 'May', impact: 56, events: 140 },
  { name: 'Jun', impact: 65, events: 160 },
]

const recentEvents = [
  {
    key: '1',
    title: '特朗普宣布对芯片加征关税',
    source: 'Twitter',
    date: '2024-01-01 12:00',
    impact: -0.73,
    status: 'analyzed',
  },
  {
    key: '2',
    title: '台积电公布Q4财报超预期',
    source: '财报',
    date: '2024-01-15 09:00',
    impact: 0.82,
    status: 'analyzed',
  },
  {
    key: '3',
    title: '英伟达发布新一代AI芯片',
    source: '新闻',
    date: '2024-01-20 14:30',
    impact: 0.65,
    status: 'processing',
  },
]

const topStocks = [
  { key: '1', code: 'TSM', name: '台积电', impact: -0.73, change: -3.5 },
  { key: '2', code: 'NVDA', name: '英伟达', impact: 0.82, change: 5.2 },
  { key: '3', code: 'AMD', name: 'AMD', impact: 0.45, change: 2.8 },
  { key: '4', code: 'INTC', name: '英特尔', impact: -0.32, change: -1.5 },
]

const Dashboard = () => {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <Statistic
            title="总分析事件"
            value={1128}
            prefix={<DatabaseOutlined />}
            valueStyle={{ color: '#3b82f6' }}
          />
          <div className="mt-2">
            <span className="text-green-600">↑ 12%</span> 过去30天
          </div>
        </Card>
        <Card>
          <Statistic
            title="平均影响准确率"
            value={78.5}
            suffix="%"
            prefix={<LineChartOutlined />}
            valueStyle={{ color: '#10b981' }}
          />
          <Progress percent={78.5} size="small" status="active" />
        </Card>
        <Card>
          <Statistic
            title="知识图谱实体"
            value={856}
            prefix={<TeamOutlined />}
            valueStyle={{ color: '#8b5cf6' }}
          />
          <div className="mt-2 text-sm text-gray-500">500+ 关系，300+ 行业</div>
        </Card>
        <Card>
          <Statistic
            title="MCP工具调用"
            value={342}
            prefix={<ApiOutlined />}
            valueStyle={{ color: '#f59e0b' }}
          />
          <div className="mt-2 text-sm text-gray-500">OpenClaw生态集成</div>
        </Card>
      </div>

      <Row gutter={16}>
        <Col span={16}>
          <Card title="影响趋势分析" className="h-full">
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={data}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="impact" stroke="#3b82f6" name="影响分数" />
                <Line type="monotone" dataKey="events" stroke="#10b981" name="事件数量" />
              </LineChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col span={8}>
          <Card title="系统状态" className="h-full">
            <div className="space-y-4">
              <div>
                <div className="flex justify-between mb-1">
                  <span>Neo4j数据库</span>
                  <Tag color="green">运行中</Tag>
                </div>
                <Progress percent={100} size="small" />
              </div>
              <div>
                <div className="flex justify-between mb-1">
                  <span>NLP解析服务</span>
                  <Tag color="green">运行中</Tag>
                </div>
                <Progress percent={95} size="small" />
              </div>
              <div>
                <div className="flex justify-between mb-1">
                  <span>涟漪传播引擎</span>
                  <Tag color="green">运行中</Tag>
                </div>
                <Progress percent={98} size="small" />
              </div>
              <div>
                <div className="flex justify-between mb-1">
                  <span>MCP Server</span>
                  <Tag color="green">运行中</Tag>
                </div>
                <Progress percent={100} size="small" />
              </div>
            </div>
          </Card>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={12}>
          <Card title="最近事件">
            <Table
              dataSource={recentEvents}
              columns={[
                { title: '事件标题', dataIndex: 'title', key: 'title', width: 200 },
                { title: '来源', dataIndex: 'source', key: 'source', width: 100 },
                { title: '时间', dataIndex: 'date', key: 'date', width: 150 },
                {
                  title: '影响',
                  dataIndex: 'impact',
                  key: 'impact',
                  width: 100,
                  render: (value) => (
                    <span className={value > 0 ? 'text-green-600' : 'text-red-600'}>
                      {value > 0 ? '+' : ''}{value}
                    </span>
                  ),
                },
                {
                  title: '状态',
                  dataIndex: 'status',
                  key: 'status',
                  width: 100,
                  render: (status) => (
                    <Tag color={status === 'analyzed' ? 'green' : 'blue'}>
                      {status === 'analyzed' ? '已分析' : '分析中'}
                    </Tag>
                  ),
                },
              ]}
              size="small"
              pagination={false}
            />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="热门股票影响">
            <Table
              dataSource={topStocks}
              columns={[
                { title: '代码', dataIndex: 'code', key: 'code', width: 80 },
                { title: '名称', dataIndex: 'name', key: 'name', width: 100 },
                {
                  title: '影响分数',
                  dataIndex: 'impact',
                  key: 'impact',
                  width: 100,
                  render: (value) => (
                    <span className={value > 0 ? 'text-green-600' : 'text-red-600'}>
                      {value > 0 ? '+' : ''}{value}
                    </span>
                  ),
                },
                {
                  title: '价格变化',
                  dataIndex: 'change',
                  key: 'change',
                  width: 100,
                  render: (value) => (
                    <span className={value > 0 ? 'text-green-600' : 'text-red-600'}>
                      {value > 0 ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
                      {Math.abs(value)}%
                    </span>
                  ),
                },
              ]}
              size="small"
              pagination={false}
            />
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default Dashboard