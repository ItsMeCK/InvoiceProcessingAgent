"use client";

import { useState } from "react";
import { runWorkflow, submitCorrection, InvoiceData } from "@/lib/api";
import { Loader2, CheckCircle, AlertTriangle, FileText } from "lucide-react";
import { cn } from "@/lib/utils";

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState<"idle" | "processing" | "review" | "success">("idle");
  const [invoice, setInvoice] = useState<InvoiceData | null>(null);
  const [originalText, setOriginalText] = useState<string>("");
  const [validationErrors, setValidationErrors] = useState<string[]>([]);

  const handleSimulate = async () => {
    setLoading(true);
    setStatus("processing");
    setInvoice(null);
    setValidationErrors([]);

    try {
      const result = await runWorkflow();

      if (result.extracted_data) {
        setInvoice(result.extracted_data);
        setOriginalText(result.invoice_text || "");
      }

      if (result.validation_result) {
        if (!result.validation_result.is_valid) {
          setValidationErrors(result.validation_result.errors);
          setStatus("review");
        } else {
          setStatus("success");
        }
      } else {
        // Fallback if no validation result but we have data
        setStatus("review");
      }

    } catch (error) {
      console.error("Workflow failed", error);
      setStatus("idle");
    } finally {
      setLoading(false);
    }
  };

  const handleCorrection = async () => {
    if (!invoice) return;
    setLoading(true);
    try {
      await submitCorrection({
        original_text: originalText,
        corrected_data: invoice,
        vendor_name: invoice.vendor_name
      });
      setStatus("success");
      setValidationErrors([]);
    } catch (error) {
      console.error("Correction failed", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-5xl mx-auto space-y-8">
        <header className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Agentic Invoice Processor</h1>
            <p className="text-gray-500">Autonomous AP Automation with Human-in-the-Loop</p>
          </div>
          <button
            onClick={handleSimulate}
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg flex items-center gap-2 disabled:opacity-50 transition-colors"
          >
            {loading ? <Loader2 className="animate-spin w-4 h-4" /> : <FileText className="w-4 h-4" />}
            Process New Email
          </button>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left Panel: Status & Context */}
          <div className="space-y-6">
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
              <h2 className="text-lg font-semibold mb-4">System Status</h2>
              <div className="space-y-4">
                {status === "idle" && (
                  <div className="text-gray-500 text-center py-8">Ready to process invoices...</div>
                )}
                {status === "processing" && (
                  <div className="flex items-center gap-3 text-blue-600">
                    <Loader2 className="animate-spin" />
                    <span>Agents are analyzing document...</span>
                  </div>
                )}
                {status === "review" && (
                  <div className="flex items-start gap-3 text-amber-600 bg-amber-50 p-4 rounded-lg">
                    <AlertTriangle className="w-5 h-5 mt-0.5" />
                    <div>
                      <p className="font-medium">Human Review Required</p>
                      <p className="text-sm mt-1">Validation failed. Please correct the data below.</p>
                      {validationErrors.length > 0 && (
                        <ul className="list-disc list-inside mt-2 text-sm text-amber-700">
                          {validationErrors.map((err, i) => <li key={i}>{err}</li>)}
                        </ul>
                      )}
                    </div>
                  </div>
                )}
                {status === "success" && (
                  <div className="flex items-center gap-3 text-green-600 bg-green-50 p-4 rounded-lg">
                    <CheckCircle className="w-5 h-5" />
                    <div>
                      <p className="font-medium">Processed Successfully</p>
                      <p className="text-sm">Invoice posted to ERP.</p>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Original Text Preview (Mocking the PDF view) */}
            {originalText && (
              <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
                <h2 className="text-lg font-semibold mb-4">Document Context</h2>
                <pre className="bg-gray-50 p-4 rounded text-sm text-gray-600 whitespace-pre-wrap font-mono">
                  {originalText}
                </pre>
              </div>
            )}
          </div>

          {/* Right Panel: Invoice Form */}
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <h2 className="text-lg font-semibold mb-4">Extracted Data</h2>
            {invoice ? (
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Vendor</label>
                    <input
                      type="text"
                      value={invoice.vendor_name}
                      onChange={(e) => setInvoice({ ...invoice, vendor_name: e.target.value })}
                      className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500 outline-none"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Invoice ID</label>
                    <input
                      type="text"
                      value={invoice.invoice_id}
                      onChange={(e) => setInvoice({ ...invoice, invoice_id: e.target.value })}
                      className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500 outline-none"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">PO Number</label>
                    <input
                      type="text"
                      value={invoice.po_number || ""}
                      onChange={(e) => setInvoice({ ...invoice, po_number: e.target.value })}
                      className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500 outline-none"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Total Amount</label>
                    <input
                      type="number"
                      value={invoice.total_amount}
                      onChange={(e) => setInvoice({ ...invoice, total_amount: parseFloat(e.target.value) })}
                      className="w-full p-2 border rounded focus:ring-2 focus:ring-blue-500 outline-none"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Line Items</label>
                  <div className="space-y-2">
                    {invoice.line_items.map((item, idx) => (
                      <div key={idx} className="grid grid-cols-12 gap-2 bg-gray-50 p-2 rounded">
                        <div className="col-span-6">
                          <input
                            value={item.description}
                            onChange={(e) => {
                              const newItems = [...invoice.line_items];
                              newItems[idx].description = e.target.value;
                              setInvoice({ ...invoice, line_items: newItems });
                            }}
                            className="w-full bg-transparent text-sm"
                          />
                        </div>
                        <div className="col-span-2 text-right text-sm text-gray-500">x{item.quantity}</div>
                        <div className="col-span-2 text-right text-sm text-gray-500">${item.unit_price}</div>
                        <div className="col-span-2 text-right text-sm font-medium">${item.total}</div>
                      </div>
                    ))}
                  </div>
                </div>

                {status === "review" && (
                  <div className="pt-4 border-t">
                    <button
                      onClick={handleCorrection}
                      disabled={loading}
                      className="w-full bg-green-600 hover:bg-green-700 text-white py-2 rounded-lg font-medium transition-colors"
                    >
                      Approve & Learn
                    </button>
                    <p className="text-xs text-center text-gray-500 mt-2">
                      Approving will update the self-healing memory for this vendor.
                    </p>
                  </div>
                )}
              </div>
            ) : (
              <div className="text-gray-400 text-center py-12">
                No data extracted yet.
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
