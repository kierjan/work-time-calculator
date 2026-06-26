'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { authAPI, chargebacksAPI, evidenceAPI } from '@/lib/api';
import { FileText, Download, Plus, Trash2, RefreshCw } from 'lucide-react';

interface Chargeback {
  id: string;
  chargeback_id: string;
  order_id: string;
  amount: number;
  currency: string;
  reason: string;
  status: string;
  evidence_generated: boolean;
  win_probability: number | null;
  created_at: string;
}

export default function Dashboard() {
  const router = useRouter();
  const [chargebacks, setChargebacks] = useState<Chargeback[]>([]);
  const [loading, setLoading] = useState(true);
  const [generatingId, setGeneratingId] = useState<string | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  
  // Form state for adding chargeback
  const [formData, setFormData] = useState({
    chargeback_id: '',
    order_id: '',
    amount: '',
    currency: 'USD',
    reason: '',
  });

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }
    loadChargebacks();
  }, []);

  const loadChargebacks = async () => {
    try {
      const response = await chargebacksAPI.getChargebacks();
      setChargebacks(response.data);
    } catch (error) {
      console.error('Failed to load chargebacks:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateEvidence = async (id: string) => {
    setGeneratingId(id);
    try {
      await evidenceAPI.generateEvidence(id);
      await loadChargebacks();
      alert('Evidence package generated successfully!');
    } catch (error: any) {
      alert('Failed to generate evidence: ' + (error.response?.data?.detail || error.message));
    } finally {
      setGeneratingId(null);
    }
  };

  const handleDownloadPDF = async (id: string) => {
    try {
      const response = await evidenceAPI.downloadPDF(id);
      const { filename, data } = response.data;
      
      // Convert base64 to blob and download
      const byteCharacters = atob(data);
      const byteNumbers = new Array(byteCharacters.length);
      for (let i = 0; i < byteCharacters.length; i++) {
        byteNumbers[i] = byteCharacters.charCodeAt(i);
      }
      const byteArray = new Uint8Array(byteNumbers);
      const blob = new Blob([byteArray], { type: 'application/pdf' });
      
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error: any) {
      alert('Failed to download PDF: ' + (error.response?.data?.detail || error.message));
    }
  };

  const handleAddChargeback = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await chargebacksAPI.createChargeback({
        ...formData,
        amount: parseFloat(formData.amount),
        shopify_store_id: '00000000-0000-0000-0000-000000000000', // Default for MVP
      });
      setShowAddModal(false);
      setFormData({ chargeback_id: '', order_id: '', amount: '', currency: 'USD', reason: '' });
      await loadChargebacks();
    } catch (error: any) {
      alert('Failed to add chargeback: ' + (error.response?.data?.detail || error.message));
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'won': return 'bg-green-100 text-green-800';
      case 'lost': return 'bg-red-100 text-red-800';
      case 'processing': return 'bg-yellow-100 text-yellow-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8 flex justify-between items-center">
          <h1 className="text-3xl font-bold text-gray-900">Chargeback Defender</h1>
          <div className="flex gap-4">
            <button
              onClick={() => setShowAddModal(true)}
              className="flex items-center gap-2 bg-primary text-white px-4 py-2 rounded-lg hover:bg-blue-700"
            >
              <Plus size={20} />
              Add Chargeback
            </button>
            <button
              onClick={() => {
                localStorage.removeItem('token');
                router.push('/login');
              }}
              className="text-gray-600 hover:text-gray-900"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-sm font-medium text-gray-500">Total Chargebacks</h3>
            <p className="text-3xl font-bold text-gray-900">{chargebacks.length}</p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-sm font-medium text-gray-500">Pending</h3>
            <p className="text-3xl font-bold text-yellow-600">
              {chargebacks.filter(cb => cb.status === 'new').length}
            </p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-sm font-medium text-gray-500">Won</h3>
            <p className="text-3xl font-bold text-green-600">
              {chargebacks.filter(cb => cb.status === 'won').length}
            </p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-sm font-medium text-gray-500">Total Amount</h3>
            <p className="text-3xl font-bold text-gray-900">
              ${chargebacks.reduce((sum, cb) => sum + cb.amount, 0).toFixed(2)}
            </p>
          </div>
        </div>

        {/* Chargebacks Table */}
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-xl font-semibold text-gray-900">Recent Chargebacks</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Chargeback ID
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Order ID
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Amount
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Reason
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Win Probability
                  </th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {chargebacks.map((cb) => (
                  <tr key={cb.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {cb.chargeback_id}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {cb.order_id}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      ${cb.amount.toFixed(2)} {cb.currency}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {cb.reason || 'N/A'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(cb.status)}`}>
                        {cb.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {cb.win_probability ? (
                        <span className={cb.win_probability >= 60 ? 'text-green-600' : cb.win_probability >= 40 ? 'text-yellow-600' : 'text-red-600'}>
                          {cb.win_probability}%
                        </span>
                      ) : '-'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <div className="flex justify-end gap-2">
                        {!cb.evidence_generated ? (
                          <button
                            onClick={() => handleGenerateEvidence(cb.id)}
                            disabled={generatingId === cb.id}
                            className="text-primary hover:text-blue-900 disabled:opacity-50"
                            title="Generate Evidence"
                          >
                            {generatingId === cb.id ? (
                              <RefreshCw className="animate-spin" size={20} />
                            ) : (
                              <RefreshCw size={20} />
                            )}
                          </button>
                        ) : (
                          <button
                            onClick={() => handleDownloadPDF(cb.id)}
                            className="text-green-600 hover:text-green-900"
                            title="Download PDF"
                          >
                            <Download size={20} />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
                {chargebacks.length === 0 && (
                  <tr>
                    <td colSpan={7} className="px-6 py-8 text-center text-gray-500">
                      No chargebacks yet. Click "Add Chargeback" to get started.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </main>

      {/* Add Chargeback Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <h2 className="text-xl font-semibold mb-4">Add New Chargeback</h2>
            <form onSubmit={handleAddChargeback} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Chargeback ID</label>
                <input
                  type="text"
                  required
                  value={formData.chargeback_id}
                  onChange={(e) => setFormData({ ...formData, chargeback_id: e.target.value })}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary focus:ring-primary sm:text-sm border p-2"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Order ID</label>
                <input
                  type="text"
                  required
                  value={formData.order_id}
                  onChange={(e) => setFormData({ ...formData, order_id: e.target.value })}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary focus:ring-primary sm:text-sm border p-2"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Amount</label>
                <input
                  type="number"
                  step="0.01"
                  required
                  value={formData.amount}
                  onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary focus:ring-primary sm:text-sm border p-2"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Reason</label>
                <select
                  value={formData.reason}
                  onChange={(e) => setFormData({ ...formData, reason: e.target.value })}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary focus:ring-primary sm:text-sm border p-2"
                >
                  <option value="">Select reason</option>
                  <option value="fraudulent">Fraudulent transaction</option>
                  <option value="not_received">Product not received</option>
                  <option value="not_as_described">Product not as described</option>
                  <option value="duplicate">Duplicate charge</option>
                  <option value="other">Other</option>
                </select>
              </div>
              <div className="flex gap-3 pt-4">
                <button
                  type="submit"
                  className="flex-1 bg-primary text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                >
                  Add Chargeback
                </button>
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="flex-1 bg-gray-200 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-300"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
