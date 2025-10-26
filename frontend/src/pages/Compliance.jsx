import React, { useState, useEffect } from 'react';
import { complianceAPI } from '../lib/api';
import Layout from '../components/Layout';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/card';
import { CheckCircle, XCircle, AlertCircle } from 'lucide-react';
import { formatDateTime } from '../lib/utils';

const Compliance = () => {
  const [scores, setScores] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadComplianceScores();
  }, []);

  const loadComplianceScores = async () => {
    try {
      setLoading(true);
      const response = await complianceAPI.getScores();
      setScores(response.data);
    } catch (error) {
      console.error('Error loading compliance scores:', error);
    } finally {
      setLoading(false);
    }
  };

  const getFrameworkName = (framework) => {
    const names = {
      nist_800_53: 'NIST 800-53',
      cis_aws: 'CIS AWS Foundations Benchmark',
      iso_27001: 'ISO 27001',
      pci_dss: 'PCI-DSS v4.0',
      hipaa: 'HIPAA',
      soc_2: 'SOC 2',
    };
    return names[framework] || framework;
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    if (score >= 40) return 'text-orange-600';
    return 'text-red-600';
  };

  const getScoreBgColor = (score) => {
    if (score >= 80) return 'bg-green-50 border-green-200';
    if (score >= 60) return 'bg-yellow-50 border-yellow-200';
    if (score >= 40) return 'bg-orange-50 border-orange-200';
    return 'bg-red-50 border-red-200';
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

  const overallScore = scores.length > 0
    ? scores.reduce((sum, s) => sum + s.overall_score, 0) / scores.length
    : 0;

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Compliance Management</h1>
          <p className="text-gray-600 mt-1">Monitor compliance across multiple frameworks</p>
        </div>

        {/* Overall Compliance Score */}
        <Card className={getScoreBgColor(overallScore)}>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-700">Overall Compliance Score</p>
                <p className="text-sm text-gray-600 mt-1">
                  Aggregate score across all compliance frameworks
                </p>
              </div>
              <div className="text-center">
                <div className={`text-5xl font-bold ${getScoreColor(overallScore)}`}>
                  {overallScore.toFixed(1)}%
                </div>
                <p className="text-xs text-gray-600 mt-1">
                  {scores.length} frameworks monitored
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Compliance Frameworks */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {scores.map((score) => (
            <Card key={score.framework} className="hover:shadow-md transition-shadow">
              <CardHeader>
                <CardTitle className="text-xl">{getFrameworkName(score.framework)}</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {/* Score Circle */}
                  <div className="flex items-center justify-center">
                    <div className="relative w-32 h-32">
                      <svg className="w-full h-full transform -rotate-90">
                        <circle
                          cx="64"
                          cy="64"
                          r="56"
                          stroke="#E5E7EB"
                          strokeWidth="8"
                          fill="none"
                        />
                        <circle
                          cx="64"
                          cy="64"
                          r="56"
                          stroke={score.overall_score >= 80 ? '#10B981' : score.overall_score >= 60 ? '#F59E0B' : '#EF4444'}
                          strokeWidth="8"
                          fill="none"
                          strokeDasharray={`${(score.overall_score / 100) * 352} 352`}
                          strokeLinecap="round"
                        />
                      </svg>
                      <div className="absolute inset-0 flex items-center justify-center">
                        <span className={`text-3xl font-bold ${getScoreColor(score.overall_score)}`}>
                          {score.overall_score.toFixed(0)}%
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Controls Stats */}
                  <div className="grid grid-cols-3 gap-4 pt-4 border-t border-gray-200">
                    <div className="text-center">
                      <div className="flex items-center justify-center mb-1">
                        <CheckCircle className="h-5 w-5 text-green-600" />
                      </div>
                      <p className="text-2xl font-bold text-green-600">{score.controls_passed}</p>
                      <p className="text-xs text-gray-600">Passed</p>
                    </div>
                    <div className="text-center">
                      <div className="flex items-center justify-center mb-1">
                        <XCircle className="h-5 w-5 text-red-600" />
                      </div>
                      <p className="text-2xl font-bold text-red-600">{score.controls_failed}</p>
                      <p className="text-xs text-gray-600">Failed</p>
                    </div>
                    <div className="text-center">
                      <div className="flex items-center justify-center mb-1">
                        <AlertCircle className="h-5 w-5 text-gray-600" />
                      </div>
                      <p className="text-2xl font-bold text-gray-900">{score.controls_total}</p>
                      <p className="text-xs text-gray-600">Total</p>
                    </div>
                  </div>

                  {/* Last Updated */}
                  <div className="pt-4 border-t border-gray-200">
                    <p className="text-xs text-gray-500">
                      Last updated: {formatDateTime(score.last_updated)}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Compliance Information */}
        <Card>
          <CardHeader>
            <CardTitle>About Compliance Frameworks</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">NIST 800-53</h4>
                <p className="text-sm text-gray-600">
                  A comprehensive framework for federal information systems and organizations, providing security and privacy controls.
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">CIS AWS Foundations Benchmark</h4>
                <p className="text-sm text-gray-600">
                  Best practice security configurations for AWS accounts and services.
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">ISO 27001</h4>
                <p className="text-sm text-gray-600">
                  International standard for information security management systems (ISMS).
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">PCI-DSS</h4>
                <p className="text-sm text-gray-600">
                  Security standards for organizations that handle credit card information.
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">HIPAA</h4>
                <p className="text-sm text-gray-600">
                  U.S. regulations for protecting sensitive patient health information.
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">SOC 2</h4>
                <p className="text-sm text-gray-600">
                  Audit standard for service organizations' security, availability, and confidentiality.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </Layout>
  );
};

export default Compliance;
