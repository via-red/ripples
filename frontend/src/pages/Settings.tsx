import { useState } from 'react'
import {
  Card,
  Form,
  Input,
  Switch,
  Select,
  Button,
  Tabs,
  InputNumber,
  Alert,
  Divider,
  Space,
  Tag,
  message,
} from 'antd'
import {
  SaveOutlined,
  ApiOutlined,
  DatabaseOutlined,
  BellOutlined,
  SecurityScanOutlined,
  UserOutlined,
  ExperimentOutlined,
} from '@ant-design/icons'

const { TabPane } = Tabs
const { Option } = Select
const { TextArea } = Input

const Settings = () => {
  const [form] = Form.useForm()
  const [activeTab, setActiveTab] = useState('api')
  const [loading, setLoading] = useState(false)

  const onFinish = async (values: any) => {
    setLoading(true)
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000))
      message.success('设置保存成功')
    } catch (error) {
      message.error('保存失败')
    } finally {
      setLoading(false)
    }
  }

  const apiSettings = [
    {
      name: 'openai_api_key',
      label: 'OpenAI API Key',
      type: 'password',
      placeholder: '输入OpenAI API Key',
      required: false,
      help: '用于事件文本分析和情感判断',
    },
    {
      name: 'openai_base_url',
      label: 'OpenAI Base URL',
      type: 'text',
      placeholder: 'https://api.openai.com/v1',
      required: false,
    },
    {
      name: 'llm_model',
      label: 'LLM模型',
      type: 'select',
      options: [
        { value: 'gpt-4o-mini', label: 'GPT-4o Mini' },
        { value: 'gpt-4o', label: 'GPT-4o' },
        { value: 'gpt-4-turbo', label: 'GPT-4 Turbo' },
        { value: 'gpt-3.5-turbo', label: 'GPT-3.5 Turbo' },
      ],
      defaultValue: 'gpt-4o-mini',
    },
    {
      name: 'tushare_token',
      label: 'Tushare Token',
      type: 'password',
      placeholder: '输入Tushare Token',
      required: false,
      help: '用于获取A股市场数据',
    },
  ]

  const databaseSettings = [
    {
      name: 'neo4j_uri',
      label: 'Neo4j URI',
      type: 'text',
      placeholder: 'bolt://localhost:7687',
      defaultValue: 'bolt://neo4j:7687',
      required: true,
    },
    {
      name: 'neo4j_user',
      label: 'Neo4j用户名',
      type: 'text',
      placeholder: 'neo4j',
      defaultValue: 'neo4j',
      required: true,
    },
    {
      name: 'neo4j_password',
      label: 'Neo4j密码',
      type: 'password',
      placeholder: '输入密码',
      required: true,
    },
    {
      name: 'redis_url',
      label: 'Redis URL',
      type: 'text',
      placeholder: 'redis://localhost:6379/0',
      defaultValue: 'redis://redis:6379/0',
      required: true,
    },
    {
      name: 'postgres_url',
      label: 'PostgreSQL URL',
      type: 'text',
      placeholder: 'postgresql://user:password@localhost:5432/ripples',
      defaultValue: 'postgresql://ripples:ripples123@postgres:5432/ripples',
      required: true,
    },
  ]

  const analysisSettings = [
    {
      name: 'default_max_hops',
      label: '默认最大传播跳数',
      type: 'number',
      min: 1,
      max: 10,
      defaultValue: 5,
      help: '涟漪传播分析的最大跳数',
    },
    {
      name: 'default_decay_factor',
      label: '默认衰减因子',
      type: 'number',
      min: 0.1,
      max: 1.0,
      step: 0.1,
      defaultValue: 0.62,
      help: '影响传播时的衰减系数',
    },
    {
      name: 'min_confidence_threshold',
      label: '最小置信度阈值',
      type: 'number',
      min: 0.1,
      max: 1.0,
      step: 0.1,
      defaultValue: 0.3,
      help: '低于此值的影响结果将被过滤',
    },
    {
      name: 'enable_auto_analysis',
      label: '自动分析新事件',
      type: 'switch',
      defaultValue: true,
    },
    {
      name: 'enable_price_correlation',
      label: '启用价格相关性分析',
      type: 'switch',
      defaultValue: true,
    },
  ]

  const notificationSettings = [
    {
      name: 'email_notifications',
      label: '邮件通知',
      type: 'switch',
      defaultValue: false,
    },
    {
      name: 'notification_email',
      label: '通知邮箱',
      type: 'text',
      placeholder: 'user@example.com',
      dependencies: ['email_notifications'],
    },
    {
      name: 'impact_threshold',
      label: '影响阈值通知',
      type: 'number',
      min: 0.1,
      max: 1.0,
      step: 0.1,
      defaultValue: 0.5,
      help: '当影响超过此值时发送通知',
    },
    {
      name: 'notification_schedule',
      label: '通知频率',
      type: 'select',
      options: [
        { value: 'realtime', label: '实时' },
        { value: 'hourly', label: '每小时' },
        { value: 'daily', label: '每日' },
        { value: 'weekly', label: '每周' },
      ],
      defaultValue: 'daily',
    },
  ]

  const mcpSettings = [
    {
      name: 'enable_mcp_server',
      label: '启用MCP服务器',
      type: 'switch',
      defaultValue: true,
      help: '为OpenClaw提供MCP工具支持',
    },
    {
      name: 'mcp_server_port',
      label: 'MCP服务器端口',
      type: 'number',
      min: 1024,
      max: 65535,
      defaultValue: 8001,
    },
    {
      name: 'available_tools',
      label: '可用工具',
      type: 'textarea',
      defaultValue: 'ripple_propagate,get_entity_info,get_historical_impact',
      help: '逗号分隔的可用工具列表',
    },
  ]

  const renderFormItem = (setting: any) => {
    const commonProps = {
      name: setting.name,
      label: setting.label,
      rules: setting.required ? [{ required: true, message: `请输入${setting.label}` }] : [],
      help: setting.help,
      style: { marginBottom: 16 },
    }

    switch (setting.type) {
      case 'password':
        return <Form.Item {...commonProps}><Input.Password placeholder={setting.placeholder} /></Form.Item>
      case 'text':
        return <Form.Item {...commonProps}><Input placeholder={setting.placeholder} /></Form.Item>
      case 'textarea':
        return <Form.Item {...commonProps}><TextArea rows={3} placeholder={setting.placeholder} /></Form.Item>
      case 'number':
        return (
          <Form.Item {...commonProps}>
            <InputNumber
              min={setting.min}
              max={setting.max}
              step={setting.step}
              style={{ width: '100%' }}
              placeholder={setting.placeholder}
            />
          </Form.Item>
        )
      case 'select':
        return (
          <Form.Item {...commonProps}>
            <Select placeholder={setting.placeholder}>
              {setting.options.map((opt: any) => (
                <Option key={opt.value} value={opt.value}>{opt.label}</Option>
              ))}
            </Select>
          </Form.Item>
        )
      case 'switch':
        return (
          <Form.Item {...commonProps} valuePropName="checked">
            <Switch />
          </Form.Item>
        )
      default:
        return null
    }
  }

  return (
    <div className="space-y-6">
      <Card title="系统设置">
        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          <TabPane
            tab={
              <span>
                <ApiOutlined />
                API配置
              </span>
            }
            key="api"
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                llm_model: 'gpt-4o-mini',
              }}
            >
              {apiSettings.map(renderFormItem)}
            </Form>
          </TabPane>

          <TabPane
            tab={
              <span>
                <DatabaseOutlined />
                数据库
              </span>
            }
            key="database"
          >
            <Form form={form} layout="vertical">
              {databaseSettings.map(renderFormItem)}
            </Form>
          </TabPane>

          <TabPane
            tab={
              <span>
                <ExperimentOutlined />
                分析设置
              </span>
            }
            key="analysis"
          >
            <Form form={form} layout="vertical">
              {analysisSettings.map(renderFormItem)}
            </Form>
          </TabPane>

          <TabPane
            tab={
              <span>
                <BellOutlined />
                通知
              </span>
            }
            key="notification"
          >
            <Form form={form} layout="vertical">
              {notificationSettings.map(renderFormItem)}
            </Form>
          </TabPane>

          <TabPane
            tab={
              <span>
                <SecurityScanOutlined />
                MCP集成
              </span>
            }
            key="mcp"
          >
            <Form form={form} layout="vertical">
              {mcpSettings.map(renderFormItem)}
              <Alert
                message="MCP配置说明"
                description="Model Context Protocol (MCP) 允许Ripples与OpenClaw等AI助手集成，提供实时的事件影响分析工具。"
                type="info"
                showIcon
                className="mb-4"
              />
            </Form>
          </TabPane>

          <TabPane
            tab={
              <span>
                <UserOutlined />
                账户
              </span>
            }
            key="account"
          >
            <Form form={form} layout="vertical">
              <Form.Item
                name="username"
                label="用户名"
                rules={[{ required: true, message: '请输入用户名' }]}
              >
                <Input placeholder="输入用户名" />
              </Form.Item>
              <Form.Item
                name="email"
                label="邮箱"
                rules={[
                  { required: true, message: '请输入邮箱' },
                  { type: 'email', message: '请输入有效的邮箱地址' },
                ]}
              >
                <Input placeholder="user@example.com" />
              </Form.Item>
              <Form.Item name="timezone" label="时区">
                <Select defaultValue="Asia/Shanghai">
                  <Option value="Asia/Shanghai">亚洲/上海 (UTC+8)</Option>
                  <Option value="America/New_York">美国/纽约 (UTC-5)</Option>
                  <Option value="Europe/London">欧洲/伦敦 (UTC+0)</Option>
                  <Option value="Asia/Tokyo">亚洲/东京 (UTC+9)</Option>
                </Select>
              </Form.Item>
            </Form>
          </TabPane>
        </Tabs>

        <Divider />

        <div className="flex justify-between">
          <div>
            <h4 className="font-medium mb-2">系统信息</h4>
            <div className="space-y-1 text-sm text-gray-600">
              <div>版本: v0.1.0</div>
              <div>后端状态: <Tag color="green">运行中</Tag></div>
              <div>知识图谱节点: 856</div>
              <div>数据库连接: <Tag color="green">正常</Tag></div>
            </div>
          </div>

          <Space>
            <Button>测试连接</Button>
            <Button
              type="primary"
              icon={<SaveOutlined />}
              loading={loading}
              onClick={() => form.submit()}
            >
              保存设置
            </Button>
          </Space>
        </div>
      </Card>

      <Card title="系统状态">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Card size="small">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm text-gray-500">Neo4j</div>
                <div className="text-lg font-bold text-green-600">正常</div>
              </div>
              <DatabaseOutlined className="text-2xl text-green-500" />
            </div>
          </Card>
          <Card size="small">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm text-gray-500">Redis</div>
                <div className="text-lg font-bold text-green-600">正常</div>
              </div>
              <DatabaseOutlined className="text-2xl text-green-500" />
            </div>
          </Card>
          <Card size="small">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm text-gray-500">PostgreSQL</div>
                <div className="text-lg font-bold text-green-600">正常</div>
              </div>
              <DatabaseOutlined className="text-2xl text-green-500" />
            </div>
          </Card>
          <Card size="small">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm text-gray-500">MCP Server</div>
                <div className="text-lg font-bold text-green-600">运行中</div>
              </div>
              <ApiOutlined className="text-2xl text-blue-500" />
            </div>
          </Card>
        </div>
      </Card>

      <Alert
        message="配置说明"
        description="修改设置后可能需要重启相关服务才能生效。生产环境建议使用环境变量管理敏感信息。"
        type="warning"
        showIcon
      />
    </div>
  )
}

export default Settings