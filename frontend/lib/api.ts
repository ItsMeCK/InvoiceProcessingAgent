import axios from 'axios';

const API_URL = 'http://localhost:8000';

export const api = axios.create({
    baseURL: API_URL,
});

export interface LineItem {
    description: str;
    quantity: number;
    unit_price: number;
    total: number;
}

export interface InvoiceData {
    invoice_id: string;
    vendor_name: string;
    po_number?: string;
    invoice_date?: string;
    total_amount: number;
    line_items: LineItem[];
}

export const runWorkflow = async () => {
    const response = await api.post('/run_workflow');
    return response.data;
};

export const submitCorrection = async (data: { original_text: string; corrected_data: InvoiceData; vendor_name: string }) => {
    const response = await api.post('/submit_correction', data);
    return response.data;
};
