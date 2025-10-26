import React, { useState, useEffect } from 'react';
import { cloudAccountsAPI } from '../lib/api';
import Layout from '../components/Layout';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Cloud, Plus, CheckCircle, XCircle, AlertCircle } from 'lucide-react';
import { formatDateTime } from '../lib/utils';

const Settings = () => {
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [creatingDemo, setCreatingDemo] = useState(false);

  useEffect(() => {
    loadAccounts();
  }, []);

  const loadAccounts = async () => {
    try {
      setLoading(true);
      const response = await cloudAccountsAPI.list();
      setAccounts(response.data);
    } catch (error) {
      console.error('Error loading accounts:', error);
    } finally {
      setLoading(false);
    }
  };

  const createDemoAccount = async () => {
    try {
      setCreatingDemo(true);
      await cloudAccountsAPI.createDemo();
      await loadAccounts();
    } catch (error) {
      console.error('Error creating demo account:', error);
      alert('Failed to create demo account');
    } finally {
      setCreatingDemo(false);
    }
  };

  const getStatusBadge = (status) => {
    const config = {
      connected: { variant: 'success', icon: CheckCircle, label: 'Connected' },
      disconnected: { variant: 'default', icon: XCircle, label: 'Disconnected' },
      error: { variant: 'critical', icon: AlertCircle, label: 'Error' },
      pending: { variant: 'medium', icon: AlertCircle, label: 'Pending' },
    };
    return config[status] || config.pending;
  };

  const getProviderIcon = (provider) => {
    return Cloud;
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
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
            <p className="text-gray-600 mt-1">Manage your cloud accounts and integrations</p>
          </div>
          <Button onClick={createDemoAccount} disabled={creatingDemo}>
            {creatingDemo ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Creating...
              </>
            ) : (
              <>
                <Plus className="h-4 w-4 mr-2" />
                Add Demo Account
              </>
            )}
          </Button>
        </div>

        {/* Cloud Accounts */}
        <Card>
          <CardHeader>
            <CardTitle>Cloud Accounts</CardTitle>
          </CardHeader>
          <CardContent>
            {accounts.length === 0 ? (
              <div className="text-center py-12">
                <Cloud className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500 mb-4">No cloud accounts connected</p>
                <Button onClick={createDemoAccount} disabled={creatingDemo}>
                  {creatingDemo ? 'Creating...' : 'Add Demo Account'}
                </Button>
              </div>
            ) : (
              <div className="space-y-4">
                {accounts.map((account) => {
                  const statusConfig = getStatusBadge(account.status);
                  const StatusIcon = statusConfig.icon;
                  const ProviderIcon = getProviderIcon(account.provider);

                  return (
                    <div
                      key={account.id}
                      className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                    >
                      <div className="flex items-center gap-4">
                        <div className="p-3 bg-blue-100 rounded-lg">
                          <ProviderIcon className="h-6 w-6 text-blue-600" />
                        </div>
                        <div>
                          <h3 className="font-semibold text-gray-900">{account.name}</h3>
                          <div className="flex items-center gap-3 mt-1">
                            <span className="text-sm text-gray-600">Provider: {account.provider.toUpperCase()}</span>
                            <span className="text-sm text-gray-600">•</span>
                            <span className="text-sm text-gray-600">Account: {account.account_id}</span>
                          </div>
                          <div className="flex items-center gap-2 mt-2">
                            <Badge variant={statusConfig.variant}>
                              <StatusIcon className="h-3 w-3 mr-1" />
                              {statusConfig.label}
                            </Badge>
                            {account.regions && account.regions.length > 0 && (
                              <Badge variant="default">
                                {account.regions.length} Regions
                              </Badge>
                            )}
                          </div>
                        </div>
                      </div>
                      <div className="text-right text-sm text-gray-600">
                        {account.last_scan ? (
                          <>
                            <p className="font-medium">Last Scan</p>
                            <p>{formatDateTime(account.last_scan)}</p>
                          </>
                        ) : (
                          <p className="text-gray-400">Not scanned yet</p>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Integration Information */}
        <Card>
          <CardHeader>
            <CardTitle>Available Integrations</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-4 bg-gray-50 rounded-lg">
                <h4 className="font-semibold text-gray-900 mb-2">AWS</h4>
                <p className="text-sm text-gray-600">
                  Connect your AWS accounts to scan EC2, S3, RDS, IAM, and more.
                </p>
              </div>
              <div className="p-4 bg-gray-50 rounded-lg opacity-50">
                <h4 className="font-semibold text-gray-900 mb-2">Azure (Coming Soon)</h4>
                <p className="text-sm text-gray-600">
                  Monitor Azure subscriptions and resource groups.
                </p>
              </div>
              <div className="p-4 bg-gray-50 rounded-lg opacity-50">
                <h4 className="font-semibold text-gray-900 mb-2">GCP (Coming Soon)</h4>
                <p className="text-sm text-gray-600">
                  Secure your Google Cloud Platform projects.
                </p>
              </div>
              <div className="p-4 bg-gray-50 rounded-lg opacity-50">
                <h4 className="font-semibold text-gray-900 mb-2">Oracle Cloud (Coming Soon)</h4>
                <p className="text-sm text-gray-600">
                  Manage security for Oracle Cloud Infrastructure.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* About CloudWeave */}
        <Card>
          <CardHeader>
            <CardTitle>About CloudWeave</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4 text-sm text-gray-600">
              <p>
                CloudWeave is an enterprise-grade Multi-Cloud Security Posture Management (CSPM) platform
                that provides real-time security visibility and automated remediation across AWS, Azure, GCP,
                and Oracle Cloud.
              </p>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-4">
                <div>
                  <p className="font-semibold text-gray-900">Version</p>
                  <p>1.0.0</p>
                </div>
                <div>
                  <p className="font-semibold text-gray-900">Status</p>
                  <p className="text-green-600">Operational</p>
                </div>
                <div>
                  <p className="font-semibold text-gray-900">API</p>
                  <p>v1.0</p>
                </div>
                <div>
                  <p className="font-semibold text-gray-900">Uptime</p>
                  <p>99.9%</p>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </Layout>
  );
};

export default Settings;
