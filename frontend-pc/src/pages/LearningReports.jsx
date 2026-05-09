import { useState, useEffect } from 'react';
import { Card, Select, Row, Col, Statistic, Table, Tag, Typography } from 'antd';
import { BookOutlined, RiseOutlined, TrophyOutlined, WarningOutlined } from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import { getChildren, getLedgerStats, getTestHistory } from '../services/api';

const { Title } = Typography;

export default function LearningReports() {
  const [children, setChildren] = useState([]);
  const [selectedChild, setSelectedChild] = useState(null);
  const [stats, setStats] = useState(null);
  const [testHistory, setTestHistory] = useState([]);

  useEffect(() => { getChildren().then(setChildren); }, []);

  useEffect(() => {
    if (selectedChild) {
      getLedgerStats(selectedChild).then(setStats);
      getTestHistory(selectedChild, { page_size: 20 }).then(
        r => setTestHistory(r.results || r)
      );
    }
  }, [selectedChild]);

  const pieOption = stats ? {
    tooltip: { trigger: 'item' },
    legend: { bottom: '0%' },
    series: [{
      type: 'pie', radius: ['40%', '70%'],
      label: { show: true, formatter: '{b}\n{d}%' },
      data: [
        { value: stats.total_learning, name: '学习中', itemStyle: { color: '#1890ff' } },
        { value: stats.total_review, name: '待复习', itemStyle: { color: '#faad14' } },
        { value: stats.total_mastered, name: '已掌握', itemStyle: { color: '#52c41a' } },
      ],
    }],
  } : null;

  const testOption = testHistory.length > 0 ? {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: testHistory.slice(0, 10).reverse().map(t =>
        new Date(t.started_at).toLocaleDateString('zh-CN')
      ),
    },
    yAxis: { type: 'value', max: 100 },
    series: [{
      data: testHistory.slice(0, 10).reverse().map(t => t.total_score),
      type: 'line', smooth: true,
      areaStyle: { color: 'rgba(255,107,53,0.2)' },
      lineStyle: { color: '#FF6B35' },
      itemStyle: { color: '#FF6B35' },
    }],
  } : null;

  const testColumns = [
    { title: '日期', dataIndex: 'started_at', key: 'started_at',
      render: (v) => new Date(v).toLocaleDateString('zh-CN') },
    { title: '类型', dataIndex: 'test_type', key: 'test_type' },
    { title: '题目数', dataIndex: 'total_questions', key: 'total_questions' },
    { title: '正确数', dataIndex: 'correct_count', key: 'correct_count' },
    { title: '得分', dataIndex: 'total_score', key: 'total_score',
      render: (v) => <Tag color={v >= 80 ? 'green' : v >= 60 ? 'orange' : 'red'}>{v}%</Tag> },
  ];

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between' }}>
        <h2>学习报告</h2>
        <Select placeholder="选择孩子" style={{ width: 200 }}
          value={selectedChild} onChange={setSelectedChild}
          options={children.map(c => ({ label: c.username, value: c.id }))} />
      </div>

      {stats && (
        <>
          <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
            <Col xs={12} sm={6}>
              <Card><Statistic title="总字数" value={stats.total_count}
                prefix={<BookOutlined />} /></Card>
            </Col>
            <Col xs={12} sm={6}>
              <Card><Statistic title="平均掌握度" value={`${Math.round(stats.average_mastery)}%`}
                prefix={<RiseOutlined />} /></Card>
            </Col>
            <Col xs={12} sm={6}>
              <Card><Statistic title="已掌握" value={stats.total_mastered}
                prefix={<TrophyOutlined />} valueStyle={{ color: '#52c41a' }} /></Card>
            </Col>
            <Col xs={12} sm={6}>
              <Card><Statistic title="薄弱字" value={stats.weak_words}
                prefix={<WarningOutlined />} valueStyle={{ color: '#ff4d4f' }} /></Card>
            </Col>
          </Row>

          <Row gutter={[16, 16]}>
            <Col xs={24} md={12}>
              <Card title="学习状态分布">
                {pieOption && <ReactECharts option={pieOption} style={{ height: 300 }} />}
              </Card>
            </Col>
            <Col xs={24} md={12}>
              <Card title="测试得分趋势">
                {testOption ? (
                  <ReactECharts option={testOption} style={{ height: 300 }} />
                ) : (
                  <div style={{ height: 300, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#8c8c8c' }}>
                    暂无测试数据
                  </div>
                )}
              </Card>
            </Col>
          </Row>

          <Card title="测试历史" style={{ marginTop: 16 }}>
            <Table rowKey="id" columns={testColumns} dataSource={testHistory}
              pagination={{ pageSize: 10 }} />
          </Card>
        </>
      )}

      {!selectedChild && (
        <Card style={{ textAlign: 'center', padding: 60 }}>
          <BarChartOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />
          <p style={{ marginTop: 16, color: '#8c8c8c' }}>请选择一位孩子查看学习报告</p>
        </Card>
      )}
    </div>
  );
}
