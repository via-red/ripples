import { useState } from 'react'
import { Card, Input, Select, Button, Table, Tag, Descriptions, Empty, Spin } from 'antd'
import { SearchOutlined, ShareAltOutlined, FilterOutlined, DownloadOutlined } from '@ant-design/icons'

const { Search } = Input
const { Option } = Select

const entityTypes = [
  { value: 'company', label: '公司', color: 'blue' },
  { value: 'industry', label: '行业', color: 'green' },
  { value: 'product', label: '产品', color: 'orange' },
  { value: 'person', label: '人物', color: 'purple' },
  { value: 'policy', label: '政策', color: 'red' },
  { value: 'event', label: '事件', color: 'cyan' },
]

const relationshipTypes = [
  { value: 'supplies', label: '供应', color: 'green' },
  { value: 'competes_with', label: '竞争', color: 'red' },
  { value: 'belongs_to', label: '属于', color: 'blue' },
  { value: 'invests_in', label: '投资', color: 'gold' },
  { value: 'regulates', label: '监管', color: 'purple' },
]

const sampleEntities = [
  {
    id: 'TSM',
    name: '台积电',
    type: 'company',
    description: '台湾积体电路制造公司，全球最大半导体代工厂',
    market_cap: '550B',
    industry: '半导体制造',
    connections: 45,
  },
  {
    id: 'semiconductor_industry',
    name: '半导体行业',
    type: 'industry',
    description: '半导体设计、制造、封测全产业链',
    companies: 120,
    growth_rate: '8.5%',
    connections: 300,
  },
  {
    id: 'chip_tariff',
    name: '芯片关税政策',
    type: 'policy',
    description: '对进口芯片加征关税的贸易政策',
    authority: '美国政府',
    effective_date: '2024-01-01',
    connections: 28,
  },
  {
    id: 'NVDA',
    name: '英伟达',
    type: 'company',
    description: '美国半导体公司，专注于GPU和AI芯片',
    market_cap: '1.2T',
    industry: '半导体设计',
    connections: 38,
  },
  {
    id: 'AI_chip',
    name: 'AI芯片',
    type: 'product',
    description: '人工智能专用处理器',
    market_size: '80B',
    growth_rate: '25%',
    connections: 52,
  },
]

const sampleRelationships = [
  {
    source: 'chip_tariff',
    source_type: 'policy',
    target: 'semiconductor_industry',
    target_type: 'industry',
    relationship: 'negatively_impacts',
    weight: -0.82,
    polarity: -1,
  },
  {
    source: 'semiconductor_industry',
    source_type: 'industry',
    target: 'TSM',
    target_type: 'company',
    relationship: 'includes',
    weight: 0.75,
    polarity: 1,
  },
  {
    source: 'NVDA',
    source_type: 'company',
    target: 'AI_chip',
    target_type: 'product',
    relationship: 'produces',
    weight: 0.9,
    polarity: 1,
  },
  {
    source: 'TSM',
    source_type: 'company',
    target: 'NVDA',
    target_type: 'company',
    relationship: 'supplies',
    weight: 0.65,
    polarity: 1,
  },
]

const KnowledgeGraph = () => {
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedType, setSelectedType] = useState<string | null>(null)
  const [selectedEntity, setSelectedEntity] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const handleSearch = (value: string) => {
    setLoading(true)
    // Simulate API call
    setTimeout(() => {
      setLoading(false)
      if (value) {
        const found = sampleEntities.find(
          (e) =>
            e.id.toLowerCase().includes(value.toLowerCase()) ||
            e.name.toLowerCase().includes(value.toLowerCase())
        )
        setSelectedEntity(found || null)
      }
    }, 500)
  }

  const handleEntityClick = (entity: any) => {
    setSelectedEntity(entity)
  }

  const filteredEntities = selectedType
    ? sampleEntities.filter((e) => e.type === selectedType)
    : sampleEntities

  return (
    <div className="space-y-6">
      <Card title="知识图谱探索">
        <div className="space-y-4">
          <div className="flex space-x-4">
            <Search
              placeholder="搜索实体 (ID或名称)"
              enterButton={<SearchOutlined />}
              size="large"
              onSearch={handleSearch}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="flex-1"
            />
            <Select
              placeholder="筛选类型"
              size="large"
              style={{ width: 150 }}
              allowClear
              onChange={setSelectedType}
            >
              {entityTypes.map((type) => (
                <Option key={type.value} value={type.value}>
                  <Tag color={type.color}>{type.label}</Tag>
                </Option>
              ))}
            </Select>
            <Button size="large" icon={<FilterOutlined />}>
              高级筛选
            </Button>
          </div>

          <div className="flex space-x-2">
            {entityTypes.map((type) => (
              <Tag
                key={type.value}
                color={type.color}
                className="cursor-pointer"
                onClick={() =>
                  setSelectedType(selectedType === type.value ? null : type.value)
                }
              >
                {type.label} {sampleEntities.filter((e) => e.type === type.value).length}
              </Tag>
            ))}
          </div>
        </div>
      </Card>

      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-2">
          <Card
            title="实体列表"
            extra={
              <Button icon={<DownloadOutlined />} size="small">
                导出
              </Button>
            }
          >
            {loading ? (
              <div className="text-center py-12">
                <Spin size="large" />
              </div>
            ) : (
              <Table
                dataSource={filteredEntities}
                columns={[
                  {
                    title: 'ID',
                    dataIndex: 'id',
                    key: 'id',
                    width: 120,
                    render: (id, record) => (
                      <Button type="link" onClick={() => handleEntityClick(record)}>
                        {id}
                      </Button>
                    ),
                  },
                  {
                    title: '名称',
                    dataIndex: 'name',
                    key: 'name',
                    width: 120,
                  },
                  {
                    title: '类型',
                    dataIndex: 'type',
                    key: 'type',
                    width: 100,
                    render: (type) => {
                      const typeInfo = entityTypes.find((t) => t.value === type)
                      return (
                        <Tag color={typeInfo?.color || 'default'}>
                          {typeInfo?.label || type}
                        </Tag>
                      )
                    },
                  },
                  {
                    title: '描述',
                    dataIndex: 'description',
                    key: 'description',
                    ellipsis: true,
                  },
                  {
                    title: '连接数',
                    dataIndex: 'connections',
                    key: 'connections',
                    width: 100,
                    render: (connections) => (
                      <Tag color="blue">
                        <ShareAltOutlined /> {connections}
                      </Tag>
                    ),
                  },
                ]}
                size="small"
                pagination={{ pageSize: 10 }}
                rowKey="id"
              />
            )}
          </Card>

          <Card title="关系列表" className="mt-6">
            <Table
              dataSource={sampleRelationships}
              columns={[
                {
                  title: '源实体',
                  dataIndex: 'source',
                  key: 'source',
                  width: 120,
                  render: (source, record) => (
                    <div>
                      <div>{source}</div>
                      <Tag color="default">
                        {record.source_type}
                      </Tag>
                    </div>
                  ),
                },
                {
                  title: '关系',
                  dataIndex: 'relationship',
                  key: 'relationship',
                  width: 150,
                  render: (relationship) => {
                    const relInfo = relationshipTypes.find((r) => r.value === relationship)
                    return (
                      <Tag color={relInfo?.color || 'default'}>
                        {relInfo?.label || relationship}
                      </Tag>
                    )
                  },
                },
                {
                  title: '权重/极性',
                  key: 'weight',
                  width: 120,
                  render: (_, record) => (
                    <div>
                      <div>权重: {record.weight}</div>
                      <div>极性: {record.polarity > 0 ? '+' : '-'}</div>
                    </div>
                  ),
                },
                {
                  title: '目标实体',
                  dataIndex: 'target',
                  key: 'target',
                  width: 120,
                  render: (target, record) => (
                    <div>
                      <div>{target}</div>
                      <Tag color="default">
                        {record.target_type}
                      </Tag>
                    </div>
                  ),
                },
              ]}
              size="small"
              pagination={{ pageSize: 10 }}
              rowKey={(record) => `${record.source}-${record.relationship}-${record.target}`}
            />
          </Card>
        </div>

        <div>
          <Card title="实体详情">
            {selectedEntity ? (
              <div className="space-y-4">
                <Descriptions column={1} size="small">
                  <Descriptions.Item label="ID">
                    <span className="font-mono">{selectedEntity.id}</span>
                  </Descriptions.Item>
                  <Descriptions.Item label="名称">
                    <span className="font-bold">{selectedEntity.name}</span>
                  </Descriptions.Item>
                  <Descriptions.Item label="类型">
                    <Tag color={entityTypes.find((t) => t.value === selectedEntity.type)?.color}>
                      {entityTypes.find((t) => t.value === selectedEntity.type)?.label}
                    </Tag>
                  </Descriptions.Item>
                  <Descriptions.Item label="描述">
                    {selectedEntity.description}
                  </Descriptions.Item>
                  <Descriptions.Item label="连接数">
                    <Tag color="blue">
                      <ShareAltOutlined /> {selectedEntity.connections}
                    </Tag>
                  </Descriptions.Item>
                  {selectedEntity.market_cap && (
                    <Descriptions.Item label="市值">
                      ${selectedEntity.market_cap}
                    </Descriptions.Item>
                  )}
                  {selectedEntity.industry && (
                    <Descriptions.Item label="行业">
                      {selectedEntity.industry}
                    </Descriptions.Item>
                  )}
                  {selectedEntity.growth_rate && (
                    <Descriptions.Item label="增长率">
                      {selectedEntity.growth_rate}
                    </Descriptions.Item>
                  )}
                </Descriptions>

                <div>
                  <h4 className="font-medium mb-2">相关实体</h4>
                  <div className="space-y-2">
                    {sampleRelationships
                      .filter(
                        (rel) =>
                          rel.source === selectedEntity.id || rel.target === selectedEntity.id
                      )
                      .slice(0, 5)
                      .map((rel, index) => (
                        <div
                          key={index}
                          className="p-2 bg-gray-50 rounded text-sm flex justify-between"
                        >
                          <div>
                            {rel.source === selectedEntity.id ? (
                              <>
                                <span className="font-medium">{rel.source}</span>
                                <span className="mx-2 text-gray-400">→</span>
                                <span>{rel.target}</span>
                              </>
                            ) : (
                              <>
                                <span>{rel.source}</span>
                                <span className="mx-2 text-gray-400">→</span>
                                <span className="font-medium">{rel.target}</span>
                              </>
                            )}
                          </div>
                          <Tag color="default">
                            {rel.relationship}
                          </Tag>
                        </div>
                      ))}
                  </div>
                </div>
              </div>
            ) : (
              <Empty
                description="选择实体查看详情"
                image={Empty.PRESENTED_IMAGE_SIMPLE}
              />
            )}
          </Card>

          <Card title="图谱统计" className="mt-6">
            <div className="space-y-3">
              <div className="flex justify-between">
                <span>总实体数</span>
                <span className="font-bold">{sampleEntities.length}</span>
              </div>
              <div className="flex justify-between">
                <span>总关系数</span>
                <span className="font-bold">{sampleRelationships.length}</span>
              </div>
              <div className="flex justify-between">
                <span>平均连接度</span>
                <span className="font-bold">
                  {(
                    sampleEntities.reduce((sum, e) => sum + e.connections, 0) /
                    sampleEntities.length
                  ).toFixed(1)}
                </span>
              </div>
              <div className="flex justify-between">
                <span>图谱密度</span>
                <span className="font-bold">0.15</span>
              </div>
              <div className="flex justify-between">
                <span>最大连通分量</span>
                <span className="font-bold">42</span>
              </div>
            </div>
          </Card>
        </div>
      </div>
    </div>
  )
}

export default KnowledgeGraph