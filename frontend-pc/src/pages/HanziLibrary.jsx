import { useState, useEffect } from 'react';
import { Table, Card, Select, Input, Tag, Button, Modal, Form, Space, message } from 'antd';
import { SearchOutlined, PlusOutlined } from '@ant-design/icons';
import { getHanziLibrary, createCustomContent, getCustomContent, deleteCustomContent } from '../services/api';

const levelLabels = { 1: '幼儿园', 2: '一年级', 3: '二年级' };

export default function HanziLibrary() {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [level, setLevel] = useState(null);
  const [search, setSearch] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const [pagination, setPagination] = useState({ current: 1, pageSize: 20, total: 0 });

  const fetchLibrary = async () => {
    setLoading(true);
    try {
      const params = { page: pagination.current, page_size: pagination.pageSize };
      if (level) params.level = level;
      if (search) params.search = search;
      const result = await getHanziLibrary(params);
      setData(result.results || result);
      setPagination(prev => ({ ...prev, total: result.count || 0 }));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchLibrary(); }, [level, pagination.current]);

  const handleAddCustom = async () => {
    const values = await form.validateFields();
    await createCustomContent({ character: values.character, note: values.note || '' });
    message.success('添加成功');
    setModalOpen(false);
    form.resetFields();
    fetchLibrary();
  };

  const columns = [
    { title: '汉字', dataIndex: 'character', key: 'character',
      render: (text) => <span style={{ fontSize: 24, fontWeight: 600 }}>{text}</span> },
    { title: '拼音', dataIndex: 'pinyin', key: 'pinyin' },
    { title: '级别', dataIndex: 'level', key: 'level',
      render: (l) => <Tag color={l === 1 ? 'green' : 'blue'}>{levelLabels[l]}</Tag> },
    { title: '笔画', dataIndex: 'strokes', key: 'strokes' },
    { title: '组词', dataIndex: 'example_words', key: 'example_words',
      render: (words) => words?.slice(0, 3).join('、') || '-' },
    { title: '类型', dataIndex: 'is_custom', key: 'is_custom',
      render: (v) => v ? <Tag color="orange">自定义</Tag> : <Tag>系统</Tag> },
  ];

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 12 }}>
        <h2>字库管理</h2>
        <Space wrap>
          <Select placeholder="级别" style={{ width: 120 }} allowClear
            value={level} onChange={setLevel}
            options={[
              { label: '幼儿园', value: 1 },
              { label: '一年级', value: 2 },
              { label: '二年级', value: 3 },
            ]} />
          <Input prefix={<SearchOutlined />} placeholder="搜索汉字" style={{ width: 160 }}
            value={search} onChange={e => setSearch(e.target.value)}
            onPressEnter={fetchLibrary} />
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
            添加自定义字
          </Button>
        </Space>
      </div>

      <Card>
        <Table rowKey="id" columns={columns} dataSource={data} loading={loading}
          pagination={{
            ...pagination,
            showTotal: (total) => `共 ${total} 字`,
            onChange: (page, pageSize) => setPagination(prev => ({ ...prev, current: page, pageSize })),
          }} />
      </Card>

      <Modal title="添加自定义汉字" open={modalOpen}
        onOk={handleAddCustom} onCancel={() => setModalOpen(false)}>
        <Form form={form} layout="vertical">
          <Form.Item name="character" label="汉字" rules={[{ required: true, message: '请输入汉字' }]}>
            <Input maxLength={1} />
          </Form.Item>
          <Form.Item name="note" label="备注">
            <Input.TextArea rows={3} placeholder="可选：添加这个词的来源或记忆提示" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
