import type { AxiosResponse } from 'axios';
import { act, fireEvent, render, screen, within } from '@testing-library/react';
import { chatApi } from '../../services/api';
import ChatbotWidget from './ChatbotWidget';

jest.mock('axios', () => ({
    isAxiosError: (error: { isAxiosError?: boolean }) => error?.isAxiosError === true
}));

jest.mock('../../services/api', () => ({
    chatApi: {
        getHistory: jest.fn(),
        sendPatient: jest.fn(),
        sendPublic: jest.fn(),
        sendStaff: jest.fn()
    }
}));

const chat = chatApi as jest.Mocked<typeof chatApi>;

function response(data: unknown): AxiosResponse {
    return { data } as AxiosResponse;
}

beforeEach(() => {
    jest.resetAllMocks();
});

function send(text: string) {
    fireEvent.change(screen.getByRole('textbox', { name: 'Tin nhắn' }), { target: { value: text } });
    fireEvent.click(screen.getByRole('button', { name: 'Gửi tin nhắn' }));
}

test('shows an emergency alert and a fixed local call link in the popup', async () => {
    chat.sendPublic.mockResolvedValue(response({ reply: 'Gọi 115 ngay.', action: 'emergency' }));
    render(<ChatbotWidget />);
    fireEvent.click(screen.getByRole('button', { name: 'Mở trợ lý' }));
    expect(screen.getByRole('textbox')).toHaveAttribute('maxlength', '2000');
    send('Tôi khó thở');
    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('Gọi 115 ngay.');
    expect(within(alert).getByRole('link', { name: 'Gọi cấp cứu 115' })).toHaveAttribute('href', 'tel:115');
    expect(chat.getHistory).not.toHaveBeenCalled();
});

test.each(['allow', 'blocked', 'refuse'])('renders %s as text without loading links or images', async action => {
    const reply = '![test](https://example.invalid/photo) <a href="tel:000">115</a>';
    chat.sendPublic.mockResolvedValue(response({ reply, action }));
    render(<ChatbotWidget position="inline" />);
    send('Giờ mở cửa');
    expect(await screen.findByText(reply)).toBeVisible();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(screen.queryByRole('link')).not.toBeInTheDocument();
    expect(screen.queryByRole('img')).not.toBeInTheDocument();
});

test.each([
    [429, '17 giây'],
    [503, 'tạm ngừng hoạt động'],
    [500, 'kiểm tra kết nối']
] as const)('keeps emergency guidance visible on HTTP %s without displaying raw errors', async (status, text) => {
    chat.sendPublic.mockRejectedValue({
        isAxiosError: true,
        response: { status, headers: { 'retry-after': '17' }, data: { detail: 'PRIVATE_ERROR' } }
    });
    render(<ChatbotWidget position="inline" />);
    send('Giờ mở cửa');
    expect(await screen.findByRole('alert')).toHaveTextContent(text);
    expect(screen.queryByText(/PRIVATE_ERROR/)).not.toBeInTheDocument();
    expect(screen.getByText(/không thay thế bác sĩ/)).toBeVisible();
    expect(screen.getByRole('link', { name: '115' })).toHaveAttribute('href', 'tel:115');
});

test('keeps the emergency number available offline without displaying the network error', async () => {
    chat.sendPublic.mockRejectedValue(new Error('PRIVATE_ERROR'));
    render(<ChatbotWidget position="inline" />);
    send('Tôi khó thở');
    expect(await screen.findByRole('alert')).toHaveTextContent('kiểm tra kết nối');
    expect(screen.queryByText(/PRIVATE_ERROR/)).not.toBeInTheDocument();
    expect(screen.getByText(/không thay thế bác sĩ/)).toBeVisible();
    expect(screen.getByRole('link', { name: '115' })).toHaveAttribute('href', 'tel:115');
});

test('routes staff without an ID to the staff endpoint for emergency checks', async () => {
    chat.sendStaff.mockResolvedValue(response({ reply: 'Gọi 115 ngay.', action: 'emergency' }));
    render(<ChatbotWidget position="inline" userRole="CLINIC_STAFF" isAuthenticated />);
    send('Cần cấp cứu');
    expect(await screen.findByRole('alert')).toHaveTextContent('Gọi 115 ngay.');
    expect(chat.sendStaff).toHaveBeenCalledWith(undefined, 'Cần cấp cứu');
    expect(chat.sendPublic).not.toHaveBeenCalled();
});

test('switching patient IDs discards pending staff replies and never fetches unscoped history', async () => {
    let finish!: (data: AxiosResponse) => void;
    const pending = new Promise<AxiosResponse>(resolve => { finish = resolve; });
    chat.sendStaff.mockReturnValueOnce(pending);
    render(<ChatbotWidget position="inline" userRole="DOCTOR" isAuthenticated />);
    const selector = screen.getByRole('spinbutton', { name: /Mã bệnh nhân/ });
    fireEvent.change(selector, { target: { value: '15' } });
    send('Câu hỏi A');
    expect(chat.sendStaff).toHaveBeenCalledWith(15, 'Câu hỏi A');
    fireEvent.change(selector, { target: { value: '16' } });
    await act(async () => {
        finish(response({ reply: 'Trả lời A', action: 'allow' }));
        await pending;
    });
    expect(screen.queryByText('Câu hỏi A')).not.toBeInTheDocument();
    expect(screen.queryByText('Trả lời A')).not.toBeInTheDocument();
    expect(screen.getByRole('textbox')).toBeEnabled();
    expect(chat.getHistory).not.toHaveBeenCalled();
    expect(chat.sendPublic).not.toHaveBeenCalled();
});

test('loads patient history for the signed-in patient and clears it after logout', async () => {
    chat.getHistory.mockResolvedValue(response([
        { chat_id: 1, role: 'user', text: 'Tin nhắn cũ', timestamp: '2026-12-29T03:00:00Z' }
    ]));
    chat.sendPatient.mockResolvedValue(response({ reply: 'Hướng dẫn đặt lịch', action: 'allow' }));
    const { rerender } = render(<ChatbotWidget position="inline" isAuthenticated userRole="PATIENT" />);
    expect(await screen.findByText('Tin nhắn cũ')).toBeInTheDocument();
    send('Đặt lịch');
    expect(await screen.findByText('Hướng dẫn đặt lịch')).toBeInTheDocument();
    expect(chat.sendPatient).toHaveBeenCalledWith('Đặt lịch');
    rerender(<ChatbotWidget position="inline" />);
    expect(screen.queryByText('Tin nhắn cũ')).not.toBeInTheDocument();
    expect(screen.queryByText('Hướng dẫn đặt lịch')).not.toBeInTheDocument();
});
