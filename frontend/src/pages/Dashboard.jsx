import React, { useState, useEffect } from 'react';
import { dashboardAPI, cloudAccountsAPI } from '../lib/api';
import Layout from '../components/Layout';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Button } from '../components/ui/button';
import { 
  Shield, 
  AlertTriangle, 
  CheckCircle, 
  Cloud, 
  TrendingDown,
  TrendingUp,
  Activity,
  Database,
  Plus
} from 'lucide-react';
import { formatDateTime } from '../lib/utils';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [riskTrends, setRiskTrends] = useState([]);
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [creatingDemo, setCreatingDemo] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [statsRes, trendsRes, accountsRes] = await Promise.all([
        dashboardAPI.getStats(),
        dashboardAPI.getRiskTrends({ days: 7 }),
        cloudAccountsAPI.list()
      ]);
      
      setStats(statsRes.data);
      setRiskTrends(trendsRes.data);
      setAccounts(accountsRes.data);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const createDemoAccount = async () => {
    try {
      setCreatingDemo(true);
      await cloudAccountsAPI.createDemo();
      await loadData();
    } catch (error) {
      console.error('Error creating demo account:', error);
      alert('Failed to create demo account');
    } finally {
      setCreatingDemo(false);
    }
  };

  const getRiskScoreColor = (score) => {
    if (score >= 80) return 'text-red-600';
    if (score >= 60) return 'text-orange-600';
    if (score >= 40) return 'text-yellow-600';
    return 'text-green-600';
  };

  const getSeverityVariant = (severity) => {
    const variants = {
      critical: 'critical',
      high: 'high',
      medium: 'medium',
      low: 'low'
    };
    return variants[severity] || 'default';
  };

  if (loading) {
    return (
      <Layout>
        <div className=\"flex items-center justify-center h-96\">
          <div className=\"animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600\"></div>
        </div>
      </Layout>
    );
  }

  if (accounts.length === 0) {
    return (
      <Layout>
        <div className=\"max-w-2xl mx-auto mt-20\">
          <Card>
            <CardContent className=\"pt-6\">
              <div className=\"text-center space-y-4\">
                <div className=\"flex justify-center\">
                  <div className=\"p-4 bg-blue-50 rounded-full\">
                    <Cloud className=\"h-12 w-12 text-blue-600\" />
                  </div>
                </div>
                <h2 className=\"text-2xl font-bold text-gray-900\">Welcome to CloudWeave</h2>
                <p className=\"text-gray-600\">
                  Get started by connecting your cloud account or exploring with demo data
                </p>
                <div className=\"flex gap-4 justify-center pt-4\">
                  <Button 
                    onClick={createDemoAccount} 
                    disabled={creatingDemo}
                    size=\"lg\"
                  >
                    {creatingDemo ? (
                      <>
                        <div className=\"animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2\"></div>
                        Creating Demo...
                      </>
                    ) : (
                      <>
                        <Plus className=\"h-5 w-5 mr-2\" />
                        Create Demo Account
                      </>
                    )}
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className=\"space-y-6\">
        {/* Header */}
        <div className=\"flex justify-between items-center\">
          <div>
            <h1 className=\"text-3xl font-bold text-gray-900\">Security Dashboard</h1>
            <p className=\"text-gray-600 mt-1\">Real-time security posture across your cloud infrastructure</p>
          </div>
        </div>

        {/* Key Metrics */}
        <div className=\"grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6\">
          {/* Overall Risk Score */}
          <Card>
            <CardContent className=\"pt-6\">
              <div className=\"flex items-center justify-between\">
                <div>
                  <p className=\"text-sm font-medium text-gray-600\">Risk Score</p>
                  <p className={`text-3xl font-bold mt-2 ${getRiskScoreColor(stats.overall_risk_score)}`}>
                    {stats.overall_risk_score.toFixed(0)}
                  </p>
                  <p className=\"text-xs text-gray-500 mt-1\">Out of 100</p>
                </div>
                <div className=\"p-3 bg-red-50 rounded-lg\">
                  <Shield className=\"h-8 w-8 text-red-600\" />
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Total Assets */}
          <Card>
            <CardContent className=\"pt-6\">
              <div className=\"flex items-center justify-between\">
                <div>
                  <p className=\"text-sm font-medium text-gray-600\">Total Assets</p>
                  <p className=\"text-3xl font-bold mt-2 text-gray-900\">{stats.total_assets}</p>
                  <p className=\"text-xs text-gray-500 mt-1\">Cloud resources</p>
                </div>
                <div className=\"p-3 bg-blue-50 rounded-lg\">
                  <Database className=\"h-8 w-8 text-blue-600\" />
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Critical Findings */}
          <Card>
            <CardContent className=\"pt-6\">
              <div className=\"flex items-center justify-between\">
                <div>
                  <p className=\"text-sm font-medium text-gray-600\">Critical Findings</p>
                  <p className=\"text-3xl font-bold mt-2 text-red-600\">{stats.critical_findings}</p>
                  <p className=\"text-xs text-gray-500 mt-1\">Requires immediate action</p>
                </div>
                <div className=\"p-3 bg-red-50 rounded-lg\">
                  <AlertTriangle className=\"h-8 w-8 text-red-600\" />
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Compliance Score */}
          <Card>
            <CardContent className=\"pt-6\">
              <div className=\"flex items-center justify-between\">
                <div>
                  <p className=\"text-sm font-medium text-gray-600\">Compliance Score</p>
                  <p className=\"text-3xl font-bold mt-2 text-green-600\">{stats.compliance_score.toFixed(0)}%</p>
                  <p className=\"text-xs text-gray-500 mt-1\">Across all frameworks</p>
                </div>
                <div className=\"p-3 bg-green-50 rounded-lg\">
                  <CheckCircle className=\"h-8 w-8 text-green-600\" />
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Findings Overview */}
        <div className=\"grid grid-cols-1 lg:grid-cols-2 gap-6\">
          {/* Findings by Severity */}
          <Card>
            <CardHeader>
              <CardTitle>Findings by Severity</CardTitle>
            </CardHeader>
            <CardContent>
              <div className=\"space-y-4\">
                <div className=\"flex items-center justify-between\">
                  <div className=\"flex items-center gap-3\">
                    <Badge variant=\"critical\">Critical</Badge>
                    <span className=\"text-sm text-gray-600\">Requires immediate action</span>
                  </div>
                  <span className=\"text-2xl font-bold text-red-600\">{stats.critical_findings}</span>
                </div>
                <div className=\"flex items-center justify-between\">
                  <div className=\"flex items-center gap-3\">
                    <Badge variant=\"high\">High</Badge>
                    <span className=\"text-sm text-gray-600\">High priority issues</span>
                  </div>
                  <span className=\"text-2xl font-bold text-orange-600\">{stats.high_findings}</span>
                </div>
                <div className=\"flex items-center justify-between\">
                  <div className=\"flex items-center gap-3\">
                    <Badge variant=\"medium\">Medium</Badge>
                    <span className=\"text-sm text-gray-600\">Medium priority issues</span>
                  </div>
                  <span className=\"text-2xl font-bold text-yellow-600\">{stats.medium_findings}</span>
                </div>
                <div className=\"flex items-center justify-between\">
                  <div className=\"flex items-center gap-3\">
                    <Badge variant=\"low\">Low</Badge>
                    <span className=\"text-sm text-gray-600\">Low priority issues</span>
                  </div>
                  <span className=\"text-2xl font-bold text-blue-600\">{stats.low_findings}</span>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Findings by Category */}
          <Card>
            <CardHeader>
              <CardTitle>Findings by Category</CardTitle>
            </CardHeader>
            <CardContent>
              <div className=\"space-y-4\">
                {Object.entries(stats.findings_by_category).map(([category, count]) => (
                  <div key={category} className=\"flex items-center justify-between\">
                    <span className=\"text-sm font-medium text-gray-700 capitalize\">
                      {category.replace('_', ' ')}
                    </span>
                    <span className=\"text-lg font-semibold text-gray-900\">{count}</span>
                  </div>
                ))}
                {Object.keys(stats.findings_by_category).length === 0 && (
                  <p className=\"text-sm text-gray-500 text-center py-4\">No findings yet</p>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Recent Findings */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Security Findings</CardTitle>
          </CardHeader>
          <CardContent>
            <div className=\"space-y-4\">
              {stats.recent_findings.slice(0, 5).map((finding) => (
                <div key={finding.id} className=\"flex items-start justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors\">
                  <div className=\"flex-1\">
                    <div className=\"flex items-center gap-3 mb-2\">
                      <Badge variant={getSeverityVariant(finding.severity)}>
                        {finding.severity.toUpperCase()}
                      </Badge>
                      <span className=\"text-xs text-gray-500\">{formatDateTime(finding.created_at)}</span>
                    </div>
                    <h4 className=\"font-medium text-gray-900 mb-1\">{finding.title}</h4>
                    <p className=\"text-sm text-gray-600\">{finding.description.substring(0, 150)}...</p>
                  </div>
                  <div className=\"ml-4\">
                    <span className={`text-2xl font-bold ${getRiskScoreColor(finding.risk_score)}`}>
                      {finding.risk_score}
                    </span>
                  </div>
                </div>
              ))}
              {stats.recent_findings.length === 0 && (
                <p className=\"text-sm text-gray-500 text-center py-8\">No findings yet</p>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Risk Trend (Last 7 Days) */}
        <Card>
          <CardHeader>
            <CardTitle>Risk Trend (Last 7 Days)</CardTitle>
          </CardHeader>
          <CardContent>
            <div className=\"space-y-2\">
              {riskTrends.map((trend, index) => {
                const prevScore = index > 0 ? riskTrends[index - 1].risk_score : trend.risk_score;
                const isImproving = trend.risk_score < prevScore;
                return (
                  <div key={index} className=\"flex items-center justify-between p-3 bg-gray-50 rounded-lg\">
                    <div className=\"flex items-center gap-4\">
                      <span className=\"text-sm font-medium text-gray-600 w-24\">
                        {new Date(trend.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                      </span>
                      <div className=\"flex items-center gap-2\">
                        {isImproving ? (
                          <TrendingDown className=\"h-4 w-4 text-green-600\" />
                        ) : (
                          <TrendingUp className=\"h-4 w-4 text-red-600\" />
                        )}
                        <span className={`text-lg font-bold ${getRiskScoreColor(trend.risk_score)}`}>
                          {trend.risk_score.toFixed(1)}
                        </span>
                      </div>
                    </div>
                    <div className=\"flex gap-4 text-sm\">
                      <span className=\"text-red-600 font-medium\">
                        {trend.critical_count} Critical
                      </span>
                      <span className=\"text-orange-600 font-medium\">
                        {trend.high_count} High
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>
      </div>
    </Layout>
  );
};

export default Dashboard;
