import React, { useState, useEffect } from 'react';
import { findingsAPI } from '../lib/api';
import Layout from '../components/Layout';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Input } from '../components/ui/input';
import { AlertTriangle, Search, CheckCircle, XCircle } from 'lucide-react';
import { formatDateTime } from '../lib/utils';

const Findings = () => {
  const [findings, setFindings] = useState([]);
  const [filteredFindings, setFilteredFindings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [severityFilter, setSeverityFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');

  useEffect(() => {
    loadFindings();
  }, []);

  useEffect(() => {
    filterFindings();
  }, [searchTerm, severityFilter, statusFilter, findings]);

  const loadFindings = async () => {
    try {
      setLoading(true);
      const response = await findingsAPI.list();
      setFindings(response.data);
    } catch (error) {
      console.error('Error loading findings:', error);
    } finally {
      setLoading(false);
    }
  };

  const filterFindings = () => {
    let filtered = findings;

    if (searchTerm) {
      filtered = filtered.filter(
        (finding) =>
          finding.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
          finding.description.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    if (severityFilter !== 'all') {
      filtered = filtered.filter((finding) => finding.severity === severityFilter);
    }

    if (statusFilter !== 'all') {
      filtered = filtered.filter((finding) => finding.status === statusFilter);
    }

    setFilteredFindings(filtered);
  };

  const getSeverityVariant = (severity) => {
    const variants = {
      critical: 'critical',
      high: 'high',
      medium: 'medium',
      low: 'low',
    };
    return variants[severity] || 'default';
  };

  const getStatusBadge = (status) => {
    const statusConfig = {
      new: { variant: 'critical', label: 'NEW', icon: AlertTriangle },
      open: { variant: 'high', label: 'OPEN', icon: AlertTriangle },
      in_progress: { variant: 'medium', label: 'IN PROGRESS', icon: AlertTriangle },
      resolved: { variant: 'success', label: 'RESOLVED', icon: CheckCircle },
      suppressed: { variant: 'default', label: 'SUPPRESSED', icon: XCircle },
    };
    return statusConfig[status] || statusConfig.new;
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-96">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Security Findings</h1>
          <p className="text-gray-600 mt-1">Review and manage security misconfigurations</p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Total</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{findings.length}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Critical</p>
              <p className="text-3xl font-bold text-red-600 mt-2">
                {findings.filter((f) => f.severity === 'critical').length}
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">High</p>
              <p className="text-3xl font-bold text-orange-600 mt-2">
                {findings.filter((f) => f.severity === 'high').length}
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Medium</p>
              <p className="text-3xl font-bold text-yellow-600 mt-2">
                {findings.filter((f) => f.severity === 'medium').length}
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Resolved</p>
              <p className="text-3xl font-bold text-green-600 mt-2">
                {findings.filter((f) => f.status === 'resolved').length}
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Filters */}
        <Card>
          <CardContent className="pt-6">
            <div className="flex flex-col md:flex-row gap-4">
              <div className="flex-1 relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <Input
                  placeholder="Search findings..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
              <div className="w-full md:w-48">
                <select
                  value={severityFilter}
                  onChange={(e) => setSeverityFilter(e.target.value)}
                  className="w-full h-10 px-3 rounded-md border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="all">All Severities</option>
                  <option value="critical">Critical</option>
                  <option value="high">High</option>
                  <option value="medium">Medium</option>
                  <option value="low">Low</option>
                </select>
              </div>
              <div className="w-full md:w-48">
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="w-full h-10 px-3 rounded-md border border-gray-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="all">All Statuses</option>
                  <option value="new">New</option>
                  <option value="open">Open</option>
                  <option value="in_progress">In Progress</option>
                  <option value="resolved">Resolved</option>
                </select>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Findings List */}
        <div className="space-y-4">
          {filteredFindings.length === 0 ? (
            <Card>
              <CardContent>
                <div className="text-center py-12">
                  <AlertTriangle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-500">No findings found</p>
                </div>
              </CardContent>
            </Card>
          ) : (
            filteredFindings.map((finding) => {
              const statusConfig = getStatusBadge(finding.status);
              const StatusIcon = statusConfig.icon;
              return (
                <Card key={finding.id} className="hover:shadow-md transition-shadow">
                  <CardContent className="pt-6">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-3 mb-3">
                          <Badge variant={getSeverityVariant(finding.severity)}>
                            {finding.severity.toUpperCase()}
                          </Badge>
                          <Badge variant={statusConfig.variant}>
                            <StatusIcon className="h-3 w-3 mr-1" />
                            {statusConfig.label}
                          </Badge>
                          <span className="text-xs text-gray-500">
                            {formatDateTime(finding.created_at)}
                          </span>
                        </div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-2">{finding.title}</h3>
                        <p className="text-sm text-gray-600 mb-4">{finding.description}</p>
                        
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                          <div>
                            <p className="text-xs font-semibold text-gray-700 mb-2">Affected Resource</p>
                            <div className="bg-gray-50 p-3 rounded">
                              <p className="text-sm font-medium text-gray-900">
                                {finding.affected_resource.name}
                              </p>
                              <p className="text-xs text-gray-500">{finding.affected_resource.type}</p>
                              <p className="text-xs text-gray-500 font-mono">
                                {finding.affected_resource.id}
                              </p>
                            </div>
                          </div>
                          <div>
                            <p className="text-xs font-semibold text-gray-700 mb-2">Remediation Steps</p>
                            <ul className="bg-gray-50 p-3 rounded space-y-1">
                              {finding.remediation_steps.slice(0, 2).map((step, idx) => (
                                <li key={idx} className="text-xs text-gray-700">
                                  {idx + 1}. {step}
                                </li>
                              ))}
                            </ul>
                          </div>
                        </div>
                      </div>
                      <div className="ml-6 text-center">
                        <p className="text-sm font-medium text-gray-600 mb-1">Risk Score</p>
                        <div className={`text-4xl font-bold ${
                          finding.risk_score >= 80 ? 'text-red-600' :
                          finding.risk_score >= 60 ? 'text-orange-600' :
                          finding.risk_score >= 40 ? 'text-yellow-600' : 'text-green-600'
                        }`}>
                          {finding.risk_score}
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              );
            })
          )}
        </div>
      </div>
    </Layout>
  );
};

export default Findings;
