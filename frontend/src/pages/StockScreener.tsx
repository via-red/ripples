import { useState } from 'react'
import {
  Card,
  Form,
  Input,
  Select,
  Slider,
  Button,
  Table,
  Tag,
  Row,
  Col,
  Statistic,
  Alert,
  Switch,
  Checkbox,
  Space,
} from 'antd'
import {
  FilterOutlined,
  SearchOutlined,
  DownloadOutlined,
  StarOutlined,
  LineChartOutlined,
  DollarOutlined,
  SafetyOutlined,
} from '@ant-design/icons'
import { Column } from '@ant-design/plots'

const { Option } = Select

const sectors = [
  { value: 'technology', label: '科技', color: 'blue' },
  { value: 'financial', label: '金融', color: 'green' },
  { value: 'healthcare', label: '医疗', color: 'cyan' },
  { value: 'consumer', label: '消费', color: 'orange' },
  { value: 'industrial', label: '工业', color: 'purple' },
  { value: 'energy', label: '能源', color: 'red' },
  { value: 'materials', label: '材料', color: 'gold' },
  { value: 'utilities', label: '公用事业', color: 'gray' },
]

const markets = [
  { value: 'SH', label: '上海' },
  { value: 'SZ', label: '深圳' },
  { value: 'HK', label: '香港' },
  { value: 'US', label: '美国' },
  { value: 'TW', label: '台湾' },
]

const sampleStocks = [
  {
    code: 'TSM',
    name: '台积电',
    market: 'TW',
    sector: 'technology',
    industry: '半导体制造',
    market_cap: 550,
    pe_ratio: 18.5,
    pb_ratio: 4.2,
    dividend_yield: 1.8,
    volatility: 0.28,
    sensitivity_score: 0.82,
    avg_impact_score: -0.15,
    event_count: 128,
    recommendation: '谨慎持有',
  },
  {
    code: 'NVDA',
    name: '英伟达',
    market: 'US',
    sector: 'technology',
    industry: '半导体设计',
    market_cap: 1200,
    pe_ratio: 65.3,
    pb_ratio: 25.8,
    dividend_yield: 0.1,
    volatility: 0.42,
    sensitivity_score: 0.95,
    avg_impact_score: 0.32,
    event_count: 95,
    recommendation: '买入',
  },
  {
    code: 'AAPL',
    name: '苹果',
    market: 'US',
    sector: 'technology',
    industry: '消费电子',
    market_cap: 2800,
    pe_ratio: 28.7,
    pb_ratio: 36.5,
    dividend_yield: 0.6,
    volatility: 0.22,
    sensitivity_score: 0.65,
    avg_impact_score: 0.12,
    event_count: 156,
    recommendation: '持有',
  },
  {
    code: 'MSFT',
    name: '微软',
    market: 'US',
    sector: 'technology',
    industry: '软件',
    market_cap: 2200,
    pe_ratio: 32.4,
    pb_ratio: 12.8,
    dividend_yield: 0.8,
    volatility: 0.19,
    sensitivity_score: 0.58,
    avg_impact_score: 0.08,
    event_count: 142,
    recommendation: '买入',
  },
  {
    code: 'JPM',
    name: '摩根大通',
    market: 'US',
    sector: 'financial',
    industry: '银行',
    market_cap: 480,
    pe_ratio: 10.2,
    pb_ratio: 1.5,
    dividend_yield: 2.8,
    volatility: 0.25,
    sensitivity_score: 0.72,
    avg_impact_score: -0.05,
    event_count: 87,
    recommendation: '持有',
  },
  {
    code: 'PFE',
    name: '辉瑞',
    market: 'US',
    sector: 'healthcare',
    industry: '制药',
    market_cap: 210,
    pe_ratio: 15.8,
    pb_ratio: 2.1,
    dividend_yield: 3.2,
    volatility: 0.31,
    sensitivity_score: 0.68,
    avg_impact_score: 0.18,
    event_count: 63,
    recommendation: '买入',
  },
]

const sectorPerformanceData = [
  { sector: '科技', impact: 0.25, volatility: 0.32 },
  { sector: '金融', impact: -0.08, volatility: 0.24 },
  { sector: '医疗', impact: 0.15, volatility: 0.28 },
  { sector: '消费', impact: 0.12, volatility: 0.26 },
  { sector: '工业', impact: 0.05, volatility: 0.29 },
  { sector: '能源', impact: -0.12, volatility: 0.35 },
]

const StockScreener = () => {
  const [form] = Form.useForm()
  const [screenedStocks, setScreenedStocks] = useState(sampleStocks)
  const [loading, setLoading] = useState(false)

  const onFinish = async (values: any) => {
    setLoading(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1500))

      // Filter stocks based on criteria
      const filtered = sampleStocks.filter(stock => {
        if (values.sectors && values.sectors.length > 0 && !values.sectors.includes(stock.sector)) {
          return false
        }
        if (values.markets && values.markets.length > 0 && !values.markets.includes(stock.market)) {
          return false
        }
        if (values.min_market_cap && stock.market_cap < values.min_market_cap) return false
        if (values.max_market_cap && stock.market_cap > values.max_market_cap) return false
        if (values.min_sensitivity && stock.sensitivity_score < values.min_sensitivity) return false
        if (values.max_volatility && stock.volatility > values.max_volatility) return false
        if (values.min_pe && stock.pe_ratio < values.min_pe) return false
        if (values.max_pe && stock.pe_ratio > values.max_pe) return false
        if (values.min_dividend && stock.dividend_yield < values.min_dividend) return false
        if (values.positive_impact_only && stock.avg_impact_score <= 0) return false
        return true
      })

      setScreenedStocks(filtered)
    } catch (error) {
      console.error('Screening failed:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    form.resetFields()
    setScreenedStocks(sampleStocks)
  }

  const getRecommendationColor = (rec: string) => {
    switch (rec) {
      case '买入':
        return 'green'
      case '谨慎持有':
        return 'orange'
      case '持有':
        return 'blue'
      case '减持':
        return 'red'
      default:
        return 'default'
    }
  }

  const sectorConfig = {
    data: sectorPerformanceData,
    xField: 'sector',
    yField: 'impact',
    seriesField: 'sector',
    color: ({ sector }: any) => {
      const colors: Record<string, string> = {
        科技: '#3b82f6',
        金融: '#10b981',
        医疗: '#06b6d4',
        消费: '#f59e0b',
        工业: '#8b5cf6',
        能源: '#ef4444',
      }
      return colors[sector] || '#94a3b8'
    },
    label: {
      position: 'top',
      style: {
        fill: '#666',
        fontSize: 12,
      },
    },
    xAxis: {
      label: {
        autoHide: true,
        autoRotate: false,
      },
    },
    slider: {
      start: 0,
      end: 1,
    },
  }

  return (
    <div className="space-y-6">
      <Card title="股票筛选条件">
        <Form
          form={form}
          layout="vertical"
          onFinish={onFinish}
          initialValues={{
            min_sensitivity: 0.5,
            max_volatility: 0.4,
          }}
        >
          <Row gutter={16}>
            <Col span={6}>
              <Form.Item name="sectors" label="行业板块">
                <Select
                  mode="multiple"
                  placeholder="选择行业"
                  options={sectors}
                  optionLabelProp="label"
                />
              </Form.Item>
            </Col>
            <Col span={6}>
              <Form.Item name="markets" label="市场">
                <Select
                  mode="multiple"
                  placeholder="选择市场"
                  options={markets}
                />
              </Form.Item>
            </Col>
            <Col span={6}>
              <Form.Item name="min_market_cap" label="最小市值 (B)">
                <Input type="number" placeholder="例如: 100" addonAfter="B" />
              </Form.Item>
            </Col>
            <Col span={6}>
              <Form.Item name="max_market_cap" label="最大市值 (B)">
                <Input type="number" placeholder="例如: 1000" addonAfter="B" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={6}>
              <Form.Item name="min_sensitivity" label="最小敏感度">
                <Slider
                  min={0}
                  max={1}
                  step={0.1}
                  marks={{
                    0: '0',
                    0.5: '0.5',
                    1: '1',
                  }}
                />
              </Form.Item>
            </Col>
            <Col span={6}>
              <Form.Item name="max_volatility" label="最大波动率">
                <Slider
                  min={0}
                  max={1}
                  step={0.1}
                  marks={{
                    0: '0',
                    0.5: '0.5',
                    1: '1',
                  }}
                />
              </Form.Item>
            </Col>
            <Col span={6}>
              <Form.Item name="min_pe" label="最小PE">
                <Input type="number" placeholder="例如: 10" />
              </Form.Item>
            </Col>
            <Col span={6}>
              <Form.Item name="max_pe" label="最大PE">
                <Input type="number" placeholder="例如: 50" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={6}>
              <Form.Item name="min_dividend" label="最小股息率 (%)">
                <Input type="number" placeholder="例如: 1" addonAfter="%" />
              </Form.Item>
            </Col>
            <Col span={6}>
              <Form.Item name="positive_impact_only" label="" valuePropName="checked">
                <Checkbox>仅显示正向影响</Checkbox>
              </Form.Item>
            </Col>
            <Col span={12} className="flex items-end justify-end space-x-2">
              <Button onClick={handleReset}>重置</Button>
              <Button
                type="primary"
                htmlType="submit"
                icon={<FilterOutlined />}
                loading={loading}
              >
                开始筛选
              </Button>
            </Col>
          </Row>
        </Form>
      </Card>

      <Row gutter={16}>
        <Col span={16}>
          <Card
            title="筛选结果"
            extra={
              <div className="flex items-center space-x-2">
                <span className="text-gray-500">共 {screenedStocks.length} 支股票</span>
                <Button size="small" icon={<DownloadOutlined />}>
                  导出结果
                </Button>
              </div>
            }
          >
            <Table
              dataSource={screenedStocks}
              columns={[
                {
                  title: '代码',
                  dataIndex: 'code',
                  key: 'code',
                  width: 80,
                  render: (code) => <span className="font-bold">{code}</span>,
                },
                {
                  title: '名称',
                  dataIndex: 'name',
                  key: 'name',
                  width: 100,
                },
                {
                  title: '市场',
                  dataIndex: 'market',
                  key: 'market',
                  width: 80,
                  render: (market) => (
                    <Tag color="blue">{markets.find(m => m.value === market)?.label}</Tag>
                  ),
                },
                {
                  title: '行业',
                  dataIndex: 'sector',
                  key: 'sector',
                  width: 100,
                  render: (sector) => {
                    const sectorInfo = sectors.find(s => s.value === sector)
                    return (
                      <Tag color={sectorInfo?.color}>{sectorInfo?.label}</Tag>
                    )
                  },
                },
                {
                  title: '市值(B)',
                  dataIndex: 'market_cap',
                  key: 'market_cap',
                  width: 100,
                  render: (value) => `$${value}B`,
                },
                {
                  title: '敏感度',
                  dataIndex: 'sensitivity_score',
                  key: 'sensitivity_score',
                  width: 100,
                  render: (value) => (
                    <div className="flex items-center">
                      <SafetyOutlined className="mr-1" />
                      {value.toFixed(2)}
                    </div>
                  ),
                },
                {
                  title: '平均影响',
                  dataIndex: 'avg_impact_score',
                  key: 'avg_impact_score',
                  width: 100,
                  render: (value) => (
                    <span className={value > 0 ? 'text-green-600' : 'text-red-600'}>
                      {value > 0 ? '+' : ''}
                      {value.toFixed(2)}
                    </span>
                  ),
                },
                {
                  title: '推荐',
                  dataIndex: 'recommendation',
                  key: 'recommendation',
                  width: 100,
                  render: (value) => (
                    <Tag color={getRecommendationColor(value)}>{value}</Tag>
                  ),
                },
                {
                  title: '操作',
                  key: 'actions',
                  width: 120,
                  render: (_, record) => (
                    <Space>
                      <Button size="small" icon={<SearchOutlined />}>详情</Button>
                      <Button size="small" icon={<StarOutlined />}>关注</Button>
                    </Space>
                  ),
                },
              ]}
              rowKey="code"
              pagination={{ pageSize: 10 }}
              loading={loading}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card title="行业表现分析" className="h-full">
            <div className="h-64">
              <Column {...sectorConfig} />
            </div>
            <div className="mt-4 space-y-2">
              {sectorPerformanceData.map((sector) => (
                <div key={sector.sector} className="flex justify-between items-center">
                  <Tag>{sector.sector}</Tag>
                  <div className="text-sm">
                    <span className={sector.impact > 0 ? 'text-green-600' : 'text-red-600'}>
                      影响: {sector.impact > 0 ? '+' : ''}{sector.impact.toFixed(2)}
                    </span>
                    <span className="ml-4 text-gray-500">
                      波动: {sector.volatility.toFixed(2)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </Card>

          <Card title="筛选统计" className="mt-6">
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="平均敏感度"
                  value={screenedStocks.reduce((sum, s) => sum + s.sensitivity_score, 0) / screenedStocks.length}
                  precision={2}
                  prefix={<SafetyOutlined />}
                  valueStyle={{ color: '#3b82f6', fontSize: 24 }}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="平均影响"
                  value={screenedStocks.reduce((sum, s) => sum + s.avg_impact_score, 0) / screenedStocks.length}
                  precision={2}
                  prefix={<LineChartOutlined />}
                  valueStyle={{
                    color: screenedStocks.reduce((sum, s) => sum + s.avg_impact_score, 0) / screenedStocks.length > 0 ? '#10b981' : '#ef4444',
                    fontSize: 24,
                  }}
                />
              </Col>
            </Row>
            <div className="mt-4">
              <div className="flex justify-between mb-1">
                <span>市值分布</span>
                <span>${screenedStocks.reduce((sum, s) => sum + s.market_cap, 0).toFixed(0)}B</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full"
                  style={{
                    width: `${Math.min(100, (screenedStocks.reduce((sum, s) => sum + s.market_cap, 0) / 5000) * 100)}%`,
                  }}
                />
              </div>
            </div>
          </Card>
        </Col>
      </Row>

      <Alert
        message="筛选说明"
        description="基于事件影响敏感度、历史表现、估值指标等多维度进行股票筛选。高敏感度股票对事件反应更强烈，适合事件驱动交易策略。"
        type="info"
        showIcon
      />
    </div>
  )
}

export default StockScreener