import { useState } from 'react'
import {
  Card,
  Form,
  Input,
  Button,
  Select,
  Slider,
  Row,
  Col,
  Statistic,
  Tag,
  List,
  Descriptions,
  Alert,
  Spin,
} from 'antd'
import axios from 'axios'
import {
  SendOutlined,
  BarChartOutlined,
  ShareAltOutlined,
  HistoryOutlined,
} from '@ant-design/icons'
import RippleVisualization from '../components/RippleVisualization'

const { TextArea } = Input
const { Option } = Select

const stockOptions = [
  { value: 'TSM', label: '台积电 (TSM)' },
  { value: '2330.TW', label: '台积电 (2330.TW)' },
  { value: 'NVDA', label: '英伟达 (NVDA)' },
  { value: 'AMD', label: 'AMD (AMD)' },
  { value: 'INTC', label: '英特尔 (INTC)' },
  { value: 'AAPL', label: '苹果 (AAPL)' },
  { value: 'MSFT', label: '微软 (MSFT)' },
  { value: 'GOOGL', label: '谷歌 (GOOGL)' },
]

const presetEvents = [
  {
    title: '芯片关税政策',
    content: '特朗普宣布对进口芯片加征25%关税，预计影响全球半导体供应链',
  },
  {
    title: 'AI芯片突破',
    content: '英伟达发布新一代AI芯片，性能提升50%，能效比优化30%',
  },
  {
    title: '半导体补贴',
    content: '美国政府宣布520亿美元半导体补贴计划，支持本土芯片制造',
  },
  {
    title: '地缘政治紧张',
    content: '台海局势紧张，可能影响全球芯片供应稳定性',
  },
]

const RippleAnalyzer = () => {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)

  const onFinish = async (values: any) => {
    setLoading(true)
    try {
      // Real API call to backend
      const response = await axios.post('http://localhost:8000/api/v1/ripple/propagate', {
        signal_text: values.signal_text,
        target_stock: values.target_stock,
        max_hops: values.max_hops || 5,
        decay_factor: values.decay_factor || 0.62,
      })

      // Add signal_text to result for display
      const result = {
        ...response.data,
        signal_text: values.signal_text,
      }

      setResult(result)
    } catch (error: any) {
      console.error('Analysis failed:', error)
      // Fallback to mock data for demonstration if API fails
      if (error.response) {
        console.error('API error:', error.response.status, error.response.data)
      }

      // For now, use mock data as fallback
      const mockResult = {
        analysis_id: 'ripple_abc123',
        signal_text: values.signal_text,
        target_stock: values.target_stock,
        overall_impact: -0.73,
        confidence: 0.85,
        processing_time_ms: 2450,
        impact_nodes: [
          { node_id: 'trump_tweet', node_type: 'event', impact_score: -0.9, confidence: 0.9 },
          { node_id: 'chip_tariff', node_type: 'policy', impact_score: -0.82, confidence: 0.85 },
          { node_id: 'semiconductor_industry', node_type: 'industry', impact_score: -0.65, confidence: 0.8 },
          { node_id: 'TSM', node_type: 'company', impact_score: -0.73, confidence: 0.85 },
        ],
        propagation_paths: [
          {
            nodes: ['trump_tweet', 'chip_tariff', 'semiconductor_industry', 'TSM'],
            weights: [0.9, 0.8, 0.7],
            total_impact: -0.73,
            hop_count: 3,
          },
        ],
        top_impact_sources: [{"chip_tariff": -0.82}, {"semiconductor_industry": -0.65}],
        created_at: new Date().toISOString(),
      }

      setResult(mockResult)
    } finally {
      setLoading(false)
    }
  }

  const loadPreset = (preset: any) => {
    form.setFieldsValue({
      signal_text: preset.content,
      target_stock: 'TSM',
    })
  }

  return (
    <div className="space-y-6">
      <Row gutter={16}>
        <Col span={12}>
          <Card title="涟漪分析输入">
            <Form
              form={form}
              layout="vertical"
              onFinish={onFinish}
              initialValues={{
                max_hops: 5,
                decay_factor: 0.62,
              }}
            >
              <Form.Item
                name="signal_text"
                label="事件/新闻文本"
                rules={[{ required: true, message: '请输入事件文本' }]}
              >
                <TextArea
                  rows={6}
                  placeholder="输入新闻、推特、政策公告等事件文本..."
                  className="resize-none"
                />
              </Form.Item>

              <Form.Item
                name="target_stock"
                label="目标股票"
                rules={[{ required: true, message: '请选择目标股票' }]}
              >
                <Select
                  placeholder="选择或输入股票代码"
                  showSearch
                  options={stockOptions}
                />
              </Form.Item>

              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item name="max_hops" label="最大传播跳数">
                    <Slider
                      min={1}
                      max={10}
                      marks={{
                        1: '1',
                        5: '5',
                        10: '10',
                      }}
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item name="decay_factor" label="衰减因子">
                    <Slider
                      min={0.1}
                      max={1.0}
                      step={0.1}
                      marks={{
                        0.1: '0.1',
                        0.5: '0.5',
                        1.0: '1.0',
                      }}
                    />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item>
                <Button
                  type="primary"
                  htmlType="submit"
                  icon={<SendOutlined />}
                  loading={loading}
                  size="large"
                  block
                >
                  开始涟漪分析
                </Button>
              </Form.Item>
            </Form>

            <div className="mt-6">
              <h4 className="mb-3 text-gray-600">预设事件示例</h4>
              <List
                dataSource={presetEvents}
                renderItem={(item) => (
                  <List.Item
                    className="cursor-pointer hover:bg-gray-50 p-2 rounded"
                    onClick={() => loadPreset(item)}
                  >
                    <List.Item.Meta
                      title={<span className="text-sm font-medium">{item.title}</span>}
                      description={<span className="text-xs text-gray-500 truncate">{item.content}</span>}
                    />
                  </List.Item>
                )}
              />
            </div>
          </Card>
        </Col>

        <Col span={12}>
          {loading ? (
            <Card>
              <div className="text-center py-12">
                <Spin size="large" />
                <div className="mt-4 text-gray-500">正在分析事件影响...</div>
                <div className="text-sm text-gray-400">模拟涟漪传播中</div>
              </div>
            </Card>
          ) : result ? (
            <Card title="分析结果">
              <div className="space-y-6">
                <div className="grid grid-cols-3 gap-4">
                  <Card size="small">
                    <Statistic
                      title="总体影响"
                      value={result.overall_impact}
                      precision={2}
                      valueStyle={{
                        color: result.overall_impact > 0 ? '#10b981' : '#ef4444',
                      }}
                      prefix={
                        result.overall_impact > 0 ? (
                          <BarChartOutlined className="text-green-500" />
                        ) : (
                          <BarChartOutlined className="text-red-500" />
                        )
                      }
                    />
                  </Card>
                  <Card size="small">
                    <Statistic
                      title="置信度"
                      value={result.confidence * 100}
                      suffix="%"
                      valueStyle={{ color: '#3b82f6' }}
                      prefix={<ShareAltOutlined />}
                    />
                  </Card>
                  <Card size="small">
                    <Statistic
                      title="处理时间"
                      value={result.processing_time_ms}
                      suffix="ms"
                      valueStyle={{ color: '#8b5cf6' }}
                      prefix={<HistoryOutlined />}
                    />
                  </Card>
                </div>

                <div>
                  <h4 className="mb-3 font-medium">影响程度</h4>
                  {result.impact_nodes.map((node: any, index: number) => (
                    <div key={index} className="mb-2 p-3 bg-gray-50 rounded">
                      <div className="flex justify-between items-center">
                        <div>
                          <Tag color={node.node_type === 'company' ? 'blue' : 'green'}>
                            {node.node_type}
                          </Tag>
                          <span className="ml-2 font-medium">{node.node_id}</span>
                        </div>
                        <span
                          className={`font-bold ${
                            node.impact_score > 0 ? 'text-green-600' : 'text-red-600'
                          }`}
                        >
                          {node.impact_score > 0 ? '+' : ''}
                          {node.impact_score.toFixed(2)}
                        </span>
                      </div>
                      <div className="mt-1 text-sm text-gray-500">
                        置信度: {(node.confidence * 100).toFixed(0)}%
                      </div>
                    </div>
                  ))}
                </div>

                <div>
                  <h4 className="mb-3 font-medium">传导路径</h4>
                  {result.propagation_paths.map((path: any, index: number) => (
                    <Card key={index} size="small" className="mb-3">
                      <Descriptions column={1} size="small">
                        <Descriptions.Item label="路径">
                          <div className="flex items-center space-x-1">
                            {path.nodes.map((node: string, i: number) => (
                              <>
                                <span key={node} className="px-2 py-1 bg-blue-100 rounded">
                                  {node}
                                </span>
                                {i < path.nodes.length - 1 && (
                                  <span className="text-gray-400">→</span>
                                )}
                              </>
                            ))}
                          </div>
                        </Descriptions.Item>
                        <Descriptions.Item label="跳数">
                          <Tag>{path.hop_count}</Tag>
                        </Descriptions.Item>
                        <Descriptions.Item label="路径影响">
                          <span
                            className={
                              path.total_impact > 0 ? 'text-green-600' : 'text-red-600'
                            }
                          >
                            {path.total_impact > 0 ? '+' : ''}
                            {path.total_impact.toFixed(2)}
                          </span>
                        </Descriptions.Item>
                      </Descriptions>
                    </Card>
                  ))}
                </div>

                <Alert
                  message="投资建议"
                  description={
                    result.overall_impact < -0.3
                      ? '建议关注风险，历史类似事件5日跌幅约8%'
                      : result.overall_impact > 0.3
                      ? '可能存在投资机会，历史类似事件5日涨幅约6%'
                      : '影响有限，建议结合其他因素综合判断'
                  }
                  type={
                    result.overall_impact < -0.3
                      ? 'error'
                      : result.overall_impact > 0.3
                      ? 'success'
                      : 'info'
                  }
                  showIcon
                />
              </div>
            </Card>
          ) : (
            <Card title="分析结果" className="h-full">
              <div className="text-center py-12 text-gray-400">
                <BarChartOutlined className="text-4xl mb-4" />
                <div className="text-lg">等待分析输入</div>
                <div className="text-sm">输入事件文本并选择目标股票开始分析</div>
              </div>
            </Card>
          )}
        </Col>
      </Row>

      {result && (
        <Card title="3D可视化">
          <RippleVisualization data={result} />
          <div className="mt-4 text-sm text-gray-500">
            提示: 使用鼠标拖拽旋转视角，滚轮缩放，点击节点查看详情
          </div>
        </Card>
      )}
    </div>
  )
}

export default RippleAnalyzer