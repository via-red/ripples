import { useState } from 'react'
import {
  Card,
  Table,
  Tag,
  Input,
  DatePicker,
  Select,
  Button,
  Space,
  Descriptions,
  Progress,
  Timeline,
  Statistic,
} from 'antd'
import {
  SearchOutlined,
  FilterOutlined,
  DownloadOutlined,
  EyeOutlined,
  BarChartOutlined,
  CalendarOutlined,
  ClockCircleOutlined,
} from '@ant-design/icons'
import dayjs from 'dayjs'

const { RangePicker } = DatePicker
const { Option } = Select

const eventTypes = [
  { value: 'policy', label: '政策', color: 'red' },
  { value: 'earnings', label: '财报', color: 'green' },
  { value: 'news', label: '新闻', color: 'blue' },
  { value: 'social_media', label: '社交媒体', color: 'orange' },
  { value: 'macro', label: '宏观', color: 'purple' },
  { value: 'industry', label: '行业', color: 'cyan' },
]

const sources = [
  { value: 'twitter', label: 'Twitter', color: 'blue' },
  { value: 'weibo', label: '微博', color: 'red' },
  { value: 'news_site', label: '新闻网站', color: 'green' },
  { value: 'official', label: '官方公告', color: 'gold' },
  { value: 'financial_report', label: '财报', color: 'purple' },
]

const sampleEvents = [
  {
    id: 'event_001',
    title: '特朗普宣布对芯片加征关税',
    content: '美国总统特朗普在推特宣布，将对进口芯片加征25%关税，立即生效',
    event_type: 'policy',
    source: 'twitter',
    source_url: 'https://twitter.com/realDonaldTrump/status/1234567890',
    published_at: '2024-01-01T12:00:00Z',
    created_at: '2024-01-01T12:05:00Z',
    analysis_status: 'completed',
    analysis_completed_at: '2024-01-01T12:07:30Z',
    tags: ['关税', '芯片', '半导体', '特朗普'],
    impact_count: 28,
    avg_impact_score: -0.73,
    max_impact_score: -0.82,
  },
  {
    id: 'event_002',
    title: '台积电公布Q4财报超预期',
    content: '台积电第四季度营收同比增长28%，净利润增长32%，均超市场预期',
    event_type: 'earnings',
    source: 'financial_report',
    source_url: 'https://www.tsmc.com/ir',
    published_at: '2024-01-15T09:00:00Z',
    created_at: '2024-01-15T09:05:00Z',
    analysis_status: 'completed',
    analysis_completed_at: '2024-01-15T09:08:15Z',
    tags: ['财报', '台积电', '半导体', '业绩'],
    impact_count: 35,
    avg_impact_score: 0.82,
    max_impact_score: 0.90,
  },
  {
    id: 'event_003',
    title: '英伟达发布新一代AI芯片',
    content: '英伟达发布H200 AI芯片，性能提升50%，能效比优化30%',
    event_type: 'news',
    source: 'news_site',
    source_url: 'https://www.nvidia.com/news',
    published_at: '2024-01-20T14:30:00Z',
    created_at: '2024-01-20T14:35:00Z',
    analysis_status: 'processing',
    analysis_completed_at: null,
    tags: ['AI芯片', '英伟达', '半导体', '创新'],
    impact_count: 0,
    avg_impact_score: 0,
    max_impact_score: 0,
  },
  {
    id: 'event_004',
    title: '美联储维持利率不变',
    content: '美联储宣布维持基准利率在5.25%-5.5%区间不变，符合市场预期',
    event_type: 'macro',
    source: 'official',
    source_url: 'https://www.federalreserve.gov',
    published_at: '2024-01-25T14:00:00Z',
    created_at: '2024-01-25T14:05:00Z',
    analysis_status: 'completed',
    analysis_completed_at: '2024-01-25T14:09:45Z',
    tags: ['美联储', '利率', '宏观', '货币政策'],
    impact_count: 42,
    avg_impact_score: -0.15,
    max_impact_score: -0.25,
  },
  {
    id: 'event_005',
    title: '半导体设备出口管制加强',
    content: '美国商务部宣布加强对华半导体设备出口管制措施',
    event_type: 'policy',
    source: 'official',
    source_url: 'https://www.commerce.gov',
    published_at: '2024-01-28T10:00:00Z',
    created_at: '2024-01-28T10:05:00Z',
    analysis_status: 'completed',
    analysis_completed_at: '2024-01-28T10:12:20Z',
    tags: ['出口管制', '半导体', '设备', '中美关系'],
    impact_count: 31,
    avg_impact_score: -0.68,
    max_impact_score: -0.75,
  },
]

const EventExplorer = () => {
  const [selectedEvent, setSelectedEvent] = useState<any>(null)
  const [dateRange, setDateRange] = useState<any>(null)
  const [eventTypeFilter, setEventTypeFilter] = useState<string | null>(null)
  const [sourceFilter, setSourceFilter] = useState<string | null>(null)
  const [searchText, setSearchText] = useState('')

  const filteredEvents = sampleEvents.filter((event) => {
    if (dateRange) {
      const [start, end] = dateRange
      const eventDate = dayjs(event.published_at)
      if (start && end && (eventDate.isBefore(start) || eventDate.isAfter(end))) {
        return false
      }
    }
    if (eventTypeFilter && event.event_type !== eventTypeFilter) return false
    if (sourceFilter && event.source !== sourceFilter) return false
    if (searchText) {
      const searchLower = searchText.toLowerCase()
      return (
        event.title.toLowerCase().includes(searchLower) ||
        event.content.toLowerCase().includes(searchLower) ||
        event.tags.some((tag) => tag.toLowerCase().includes(searchLower))
      )
    }
    return true
  })

  const handleViewDetails = (event: any) => {
    setSelectedEvent(event)
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'green'
      case 'processing':
        return 'blue'
      case 'pending':
        return 'orange'
      case 'failed':
        return 'red'
      default:
        return 'default'
    }
  }

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed':
        return '已分析'
      case 'processing':
        return '分析中'
      case 'pending':
        return '待分析'
      case 'failed':
        return '分析失败'
      default:
        return status
    }
  }

  return (
    <div className="space-y-6">
      <Card title="事件探索">
        <div className="space-y-4">
          <div className="flex flex-wrap gap-4">
            <Input
              placeholder="搜索事件标题、内容或标签"
              prefix={<SearchOutlined />}
              style={{ width: 300 }}
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
            />
            <RangePicker
              showTime
              format="YYYY-MM-DD HH:mm"
              placeholder={['开始时间', '结束时间']}
              onChange={setDateRange}
            />
            <Select
              placeholder="事件类型"
              style={{ width: 120 }}
              allowClear
              onChange={setEventTypeFilter}
            >
              {eventTypes.map((type) => (
                <Option key={type.value} value={type.value}>
                  <Tag color={type.color}>{type.label}</Tag>
                </Option>
              ))}
            </Select>
            <Select
              placeholder="来源"
              style={{ width: 120 }}
              allowClear
              onChange={setSourceFilter}
            >
              {sources.map((source) => (
                <Option key={source.value} value={source.value}>
                  <Tag color={source.color}>{source.label}</Tag>
                </Option>
              ))}
            </Select>
            <Button icon={<FilterOutlined />}>更多筛选</Button>
            <Button icon={<DownloadOutlined />} type="primary">
              导出数据
            </Button>
          </div>

          <div className="flex space-x-2">
            {eventTypes.map((type) => (
              <Tag
                key={type.value}
                color={type.color}
                className="cursor-pointer"
                onClick={() =>
                  setEventTypeFilter(eventTypeFilter === type.value ? null : type.value)
                }
              >
                {type.label}{' '}
                {sampleEvents.filter((e) => e.event_type === type.value).length}
              </Tag>
            ))}
          </div>
        </div>
      </Card>

      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-2">
          <Card
            title="事件列表"
            extra={
              <Space>
                <span className="text-gray-500">
                  共 {filteredEvents.length} 个事件
                </span>
                <Button size="small" icon={<BarChartOutlined />}>
                  批量分析
                </Button>
              </Space>
            }
          >
            <Table
              dataSource={filteredEvents}
              columns={[
                {
                  title: '事件标题',
                  dataIndex: 'title',
                  key: 'title',
                  width: 200,
                  ellipsis: true,
                },
                {
                  title: '类型',
                  dataIndex: 'event_type',
                  key: 'event_type',
                  width: 100,
                  render: (type) => {
                    const typeInfo = eventTypes.find((t) => t.value === type)
                    return (
                      <Tag color={typeInfo?.color || 'default'}>
                        {typeInfo?.label || type}
                      </Tag>
                    )
                  },
                },
                {
                  title: '来源',
                  dataIndex: 'source',
                  key: 'source',
                  width: 100,
                  render: (source) => {
                    const sourceInfo = sources.find((s) => s.value === source)
                    return (
                      <Tag color={sourceInfo?.color || 'default'}>
                        {sourceInfo?.label || source}
                      </Tag>
                    )
                  },
                },
                {
                  title: '发布时间',
                  dataIndex: 'published_at',
                  key: 'published_at',
                  width: 150,
                  render: (date) => dayjs(date).format('MM-DD HH:mm'),
                },
                {
                  title: '状态',
                  dataIndex: 'analysis_status',
                  key: 'analysis_status',
                  width: 100,
                  render: (status) => (
                    <Tag color={getStatusColor(status)}>{getStatusText(status)}</Tag>
                  ),
                },
                {
                  title: '平均影响',
                  dataIndex: 'avg_impact_score',
                  key: 'avg_impact_score',
                  width: 120,
                  render: (score) => (
                    <span className={score > 0 ? 'text-green-600' : 'text-red-600'}>
                      {score > 0 ? '+' : ''}
                      {score.toFixed(2)}
                    </span>
                  ),
                },
                {
                  title: '操作',
                  key: 'actions',
                  width: 100,
                  render: (_, record) => (
                    <Button
                      size="small"
                      icon={<EyeOutlined />}
                      onClick={() => handleViewDetails(record)}
                    >
                      详情
                    </Button>
                  ),
                },
              ]}
              rowKey="id"
              pagination={{ pageSize: 10 }}
              onRow={(record) => ({
                onClick: () => handleViewDetails(record),
                className: 'cursor-pointer',
              })}
            />
          </Card>
        </div>

        <div>
          <Card title="事件详情">
            {selectedEvent ? (
              <div className="space-y-4">
                <Descriptions column={1} size="small">
                  <Descriptions.Item label="事件ID">
                    <span className="font-mono">{selectedEvent.id}</span>
                  </Descriptions.Item>
                  <Descriptions.Item label="标题">
                    <span className="font-bold">{selectedEvent.title}</span>
                  </Descriptions.Item>
                  <Descriptions.Item label="类型">
                    <Tag
                      color={
                        eventTypes.find((t) => t.value === selectedEvent.event_type)?.color
                      }
                    >
                      {eventTypes.find((t) => t.value === selectedEvent.event_type)?.label}
                    </Tag>
                  </Descriptions.Item>
                  <Descriptions.Item label="来源">
                    <Tag
                      color={sources.find((s) => s.value === selectedEvent.source)?.color}
                    >
                      {sources.find((s) => s.value === selectedEvent.source)?.label}
                    </Tag>
                  </Descriptions.Item>
                  <Descriptions.Item label="发布时间">
                    <div className="flex items-center">
                      <CalendarOutlined className="mr-1" />
                      {dayjs(selectedEvent.published_at).format('YYYY-MM-DD HH:mm:ss')}
                    </div>
                  </Descriptions.Item>
                  <Descriptions.Item label="分析状态">
                    <Tag color={getStatusColor(selectedEvent.analysis_status)}>
                      {getStatusText(selectedEvent.analysis_status)}
                    </Tag>
                    {selectedEvent.analysis_completed_at && (
                      <div className="mt-1 text-xs text-gray-500">
                        <ClockCircleOutlined className="mr-1" />
                        完成于 {dayjs(selectedEvent.analysis_completed_at).format('HH:mm:ss')}
                      </div>
                    )}
                  </Descriptions.Item>
                  <Descriptions.Item label="内容">
                    <div className="max-h-32 overflow-y-auto p-2 bg-gray-50 rounded text-sm">
                      {selectedEvent.content}
                    </div>
                  </Descriptions.Item>
                  <Descriptions.Item label="标签">
                    <div className="flex flex-wrap gap-1">
                      {selectedEvent.tags.map((tag: string) => (
                        <Tag key={tag} color="blue">
                          {tag}
                        </Tag>
                      ))}
                    </div>
                  </Descriptions.Item>
                </Descriptions>

                <div className="grid grid-cols-2 gap-4">
                  <Card size="small">
                    <Statistic
                      title="影响实体数"
                      value={selectedEvent.impact_count}
                      valueStyle={{ color: '#3b82f6' }}
                    />
                  </Card>
                  <Card size="small">
                    <Statistic
                      title="平均影响"
                      value={selectedEvent.avg_impact_score}
                      precision={2}
                      valueStyle={{
                        color: selectedEvent.avg_impact_score > 0 ? '#10b981' : '#ef4444',
                      }}
                    />
                  </Card>
                </div>

                <div>
                  <h4 className="font-medium mb-2">影响分布</h4>
                  <Progress
                    percent={Math.abs(selectedEvent.avg_impact_score) * 100}
                    strokeColor={
                      selectedEvent.avg_impact_score > 0 ? '#10b981' : '#ef4444'
                    }
                    format={(percent) =>
                      `${selectedEvent.avg_impact_score > 0 ? '+' : ''}${(
                        (percent || 0) / 100
                      ).toFixed(2)}`
                    }
                  />
                </div>

                <Button type="primary" block icon={<BarChartOutlined />}>
                  查看详细分析报告
                </Button>
              </div>
            ) : (
              <div className="text-center py-8 text-gray-400">
                <BarChartOutlined className="text-3xl mb-3" />
                <div>选择事件查看详情</div>
              </div>
            )}
          </Card>

          <Card title="事件时间线" className="mt-6">
            <Timeline
              items={sampleEvents.slice(0, 4).map((event) => ({
                color: event.avg_impact_score > 0 ? 'green' : 'red',
                children: (
                  <div>
                    <div className="font-medium">{event.title}</div>
                    <div className="text-sm text-gray-500">
                      {dayjs(event.published_at).format('MM-DD HH:mm')}
                    </div>
                    <div className="text-xs">
                      影响:{' '}
                      <span
                        className={
                          event.avg_impact_score > 0 ? 'text-green-600' : 'text-red-600'
                        }
                      >
                        {event.avg_impact_score > 0 ? '+' : ''}
                        {event.avg_impact_score.toFixed(2)}
                      </span>
                    </div>
                  </div>
                ),
              }))}
            />
          </Card>
        </div>
      </div>
    </div>
  )
}

export default EventExplorer