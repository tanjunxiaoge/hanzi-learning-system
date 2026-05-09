import { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Input, InputNumber, Select, Space, Popconfirm, Card, message } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { getChildren, createChild, updateChild, deleteChild } from '../services/api';

export default function ChildrenManage() {
  const [children, setChildren] = useState([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingChild, setEditingChild] = useState(null);
  const [form] = Form.useForm();

  const loadChildren = () => {
    setLoading(true);
    getChildren().then(setChildren).finally(() => setLoading(false));
  };

  useEffect(() => { loadChildren(); }, []);

  const handleCreate = () => {
    setEditingChild(null);
    form.resetFields();
    setModalOpen(true);
  };

  const handleEdit = (record) => {
    setEditingChild(record);
    form.setFieldsValue(record);
    setModalOpen(true);
  };

  const handleDelete = async (id) => {
    await deleteChild(id);
    message.success('删除成功');
    loadChildren();
  };

  const handleSubmit = async () => {
    const values = await form.validateFields();
    if (editingChild) {
      await updateChild(editingChild.id, values);
      message.success('更新成功');
    } else {
      await createChild(values);
      message.success('创建成功');
    }
    setModalOpen(false);
    loadChildren();
  };

  const columns = [
    { title: '昵称', dataIndex: 'username', key: 'username' },
    { title: '年龄', dataIndex: 'age', key: 'age' },
    { title: '年级', dataIndex: 'grade', key: 'grade' },
    { title: '每日字数', dataIndex: 'daily_word_limit', key: 'daily_word_limit' },
    { title: '每日测试题', dataIndex: 'daily_test_limit', key: 'daily_test_limit' },
    {
      title: '操作', key: 'action',
      render: (_, record) => (
        <Space>
          <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record)}>编辑</Button>
          <Popconfirm title="确定删除?" onConfirm={() => handleDelete(record.id)}>
            <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between' }}>
        <h2>孩子管理</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>添加孩子</Button>
      </div>
      <Card>
        <Table rowKey="id" dataSource={children} columns={columns} loading={loading}
          pagination={false} />
      </Card>
      <Modal title={editingChild ? '编辑孩子' : '添加孩子'} open={modalOpen}
        onOk={handleSubmit} onCancel={() => setModalOpen(false)} destroyOnClose>
        <Form form={form} layout="vertical">
          <Form.Item name="username" label="昵称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="age" label="年龄">
            <InputNumber min={2} max={18} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="grade" label="年级">
            <Select options={[
              { label: '幼儿园小班', value: '幼儿园小班' },
              { label: '幼儿园中班', value: '幼儿园中班' },
              { label: '幼儿园大班', value: '幼儿园大班' },
              { label: '小学一年级', value: '小学一年级' },
              { label: '小学二年级', value: '小学二年级' },
              { label: '小学三年级', value: '小学三年级' },
            ]} />
          </Form.Item>
          <Form.Item name="daily_word_limit" label="每日学习字数上限" initialValue={5}>
            <InputNumber min={1} max={20} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="daily_test_limit" label="每日测试题上限" initialValue={10}>
            <InputNumber min={5} max={50} style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
