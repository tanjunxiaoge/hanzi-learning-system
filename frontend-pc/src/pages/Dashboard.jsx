import { useState, useEffect } from 'react';
import { Row, Col, Card, Statistic, Table, Tag, Select, Space, Typography } from 'antd';
import { TeamOutlined, BookOutlined, TrophyOutlined, RiseOutlined } from '@ant-design/icons';
import { getChildren, getLedgerStats, getTodayStudy } from '../services/api';

const { Title } = Typography;

export default function Dashboard() {
  const [children, setChildren] = useState([]);
  const [selectedChild, setSelectedChild] = useState(null);
  const [stats, setStats] = useState(null);
  const [todayStudy, setTodayStudy] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getChildren().then(setChildren);
  }, []);

  useEffect(() => {
    if (selectedChild) {
      setLoading(true);
      Promise.all([
        getLedgerStats(selectedChild),
        getTodayStudy(selectedChild),
      ]).then(([s, t]) => {
        setStats(s);
        setTodayStudy(t);
      }).finally(() => setLoading(false));
    }
  }, [selectedChild]);

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Title level={3}>学习仪表盘</Title>
        <Select placeholder="选择孩子" style={{ width: 200 }}
          value={selectedChild} onChange={setSelectedChild}
          options={children.map(c => ({ label: c.username, value: c.id }))} />
      </div>

      {stats && (
        <>
          <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
            <Col xs={12} sm={6}>
              <Card className="stat-card">
                <Statistic title="学习中" value={stats.total_learning}
                  prefix={<BookOutlined style={{ color: '#1890ff' }} />} />
              </Card>
            </Col>
            <Col xs={12} sm={6}>
              <Card className="stat-card">
                <Statistic title="待复习" value={stats.total_review}
                  prefix={<RiseOutlined style={{ color: '#faad14' }} />} />
              </Card>
            </Col>
            <Col xs={12} sm={6}>
              <Card className="stat-card">
                <Statistic title="已掌握" value={stats.total_mastered}
                  prefix={<TrophyOutlined style={{ color: '#52c41a' }} />} />
              </Card>
            </Col>
            <Col xs={12} sm={6}>
              <Card className="stat-card">
                <Statistic title="今日学习" value={stats.today_studied}
                  prefix={<TeamOutlined style={{ color: '#FF6B35' }} />} />
              </Card>
            </Col>
          </Row>

          <Row gutter={[16, 16]}>
            <Col xs={24} md={12}>
              <Card title="今日推荐" loading={loading}>
                {todayStudy && (
                  <>
                    <Title level={5}>新字 ({todayStudy.new_chars?.length || 0}个)</Title>
                    <Space wrap>
                      {todayStudy.new_chars?.map(c => (
                        <Tag key={c.id} color="blue" style={{ fontSize: 16, padding: '4px 12px' }}>
                          {c.character}
                        </Tag>
                      ))}
                    </Space>
                    <Title level={5} style={{ marginTop: 16 }}>待复习 ({todayStudy.review_chars?.length || 0}个)</Title>
                    <Space wrap>
                      {todayStudy.review_chars?.map(r => (
                        <Tag key={r.id} color="orange" style={{ fontSize: 16, padding: '4px 12px' }}>
                          {r.character}
                        </Tag>
                      ))}
                    </Space>
                  </>
                )}
              </Card>
            </Col>
            <Col xs={24} md={12}>
              <Card title="学习概览" loading={loading}>
                <p>平均掌握度: <strong>{Math.round(stats.average_mastery)}%</strong></p>
                <p>总字数: <strong>{stats.total_count}</strong></p>
                <p>薄弱字: <strong style={{ color: '#ff4d4f' }}>{stats.weak_words}</strong> (错误率较高)</p>
                <p>已掌握率: <strong>
                  {stats.total_count > 0
                    ? Math.round(stats.total_mastered / stats.total_count * 100)
                    : 0}%
                </strong></p>
              </Card>
            </Col>
          </Row>
        </>
      )}

      {!selectedChild && (
        <Card style={{ textAlign: 'center', padding: 60 }}>
          <TeamOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />
          <p style={{ marginTop: 16, color: '#8c8c8c' }}>请选择一位孩子查看学习情况</p>
        </Card>
      )}
    </div>
  );
}
