import { useState, useEffect } from 'react';
import { Table, Card, Select, Tag, Input, Button, Space, Progress, message, Row, Col } from 'antd';
import { SearchOutlined, ExportOutlined, CheckOutlined } from '@ant-design/icons';
import { getChildren, getLedger, batchUpdateStatus } from '../services/api';
import * as XLSX from 'xlsx';

const statusColors = { learning: 'blue', review: 'orange', mastered: 'green' };
const statusLabels = { learning: '学习中', review: '待复习', mastered: '已掌握' };

export default function Ledger() {
  const [children, setChildren] = useState([]);
  const [selectedChild, setSelectedChild] = useState(null);
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState(null);
  const [search, setSearch] = useState('');
  const [selectedRows, setSelectedRows] = useState([]);
  const [pagination, setPagination] = useState({ current: 1, pageSize: 20, total: 0 });

  useEffect(() => { getChildren().then(setChildren); }, []);

  useEffect(() => {
    if (selectedChild) fetchLedger();
  }, [selectedChild, statusFilter, pagination.current]);

  const fetchLedger = async () => {
    setLoading(true);
    try {
      const params = { page: pagination.current, page_size: pagination.pageSize };
      if (statusFilter) params.status = statusFilter;
      if (search) params.search = search;
      const result = await getLedger(selectedChild, params);
      setData(result.results || result);
      setPagination(prev => ({ ...prev, total: result.count || 0 }));
    } finally {
      setLoading(false);
    }
  };

  const handleBatchStatus = async (status) => {
    if (selectedRows.length === 0) {
      message.warning('请先选择字');
      return;
    }
    await batchUpdateStatus(selectedChild, {
      record_ids: selectedRows,
      status,
    });
    message.success('批量更新成功');
    setSelectedRows([]);
    fetchLedger();
  };

  const handleExport = () => {
    const ws = XLSX.utils.json_to_sheet(data.map(r => ({
      汉字: r.character, 拼音: r.pinyin, 状态: statusLabels[r.status],
      掌握度: r.mastery_score, 学习次数: r.study_count,
      错误次数: r.wrong_count, 最后测试: r.last_tested_at,
    })));
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, '台账');
    XLSX.writeFile(wb, '生字台账.xlsx');
    message.success('导出成功');
  };

  const columns = [
    { title: '汉字', dataIndex: 'character', key: 'character',
      render: (text) => <span style={{ fontSize: 20, fontWeight: 600 }}>{text}</span> },
    { title: '拼音', dataIndex: 'pinyin', key: 'pinyin' },
    { title: '状态', dataIndex: 'status', key: 'status',
      render: (s) => <Tag color={statusColors[s]}>{statusLabels[s]}</Tag> },
    { title: '掌握度', dataIndex: 'mastery_score', key: 'mastery_score',
      render: (v) => <Progress percent={v} size="small" strokeColor={
        v >= 85 ? '#52c41a' : v >= 60 ? '#1890ff' : '#faad14'
      } /> },
    { title: '学习次数', dataIndex: 'study_count', key: 'study_count' },
    { title: '错误次数', dataIndex: 'wrong_count', key: 'wrong_count',
      render: (v) => <span style={{ color: v > 3 ? '#ff4d4f' : undefined }}>{v}</span> },
    { title: '下次复习', dataIndex: 'next_review_at', key: 'next_review_at',
      render: (v) => v ? new Date(v).toLocaleDateString('zh-CN') : '-' },
  ];

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 12 }}>
        <h2>生字台账</h2>
        <Space wrap>
          <Select placeholder="选择孩子" style={{ width: 160 }}
            value={selectedChild} onChange={setSelectedChild}
            options={children.map(c => ({ label: c.username, value: c.id }))} />
          <Select placeholder="状态过滤" style={{ width: 120 }} allowClear
            value={statusFilter} onChange={setStatusFilter}
            options={[
              { label: '学习中', value: 'learning' },
              { label: '待复习', value: 'review' },
              { label: '已掌握', value: 'mastered' },
            ]} />
          <Input prefix={<SearchOutlined />} placeholder="搜索汉字" style={{ width: 160 }}
            value={search} onChange={e => setSearch(e.target.value)}
            onPressEnter={fetchLedger} />
          <Button icon={<ExportOutlined />} onClick={handleExport}>导出</Button>
        </Space>
      </div>

      {selectedChild && (
        <Space style={{ marginBottom: 16 }}>
          <Button size="small" onClick={() => handleBatchStatus('mastered')}
            disabled={selectedRows.length === 0}>标记已掌握</Button>
          <Button size="small" onClick={() => handleBatchStatus('review')}
            disabled={selectedRows.length === 0}>标记待复习</Button>
          <Button size="small" onClick={() => handleBatchStatus('learning')}
            disabled={selectedRows.length === 0}>重置学习中</Button>
        </Space>
      )}

      <Card>
        {selectedChild ? (
          <Table rowKey="id" columns={columns} dataSource={data} loading={loading}
            rowSelection={{
              selectedRowKeys: selectedRows,
              onChange: (keys) => setSelectedRows(keys),
            }}
            pagination={{
              ...pagination,
              showTotal: (total) => `共 ${total} 条`,
              onChange: (page, pageSize) => setPagination(prev => ({ ...prev, current: page, pageSize })),
            }} />
        ) : (
          <div style={{ textAlign: 'center', padding: 60, color: '#8c8c8c' }}>
            请先选择一位孩子
          </div>
        )}
      </Card>
    </div>
  );
}
