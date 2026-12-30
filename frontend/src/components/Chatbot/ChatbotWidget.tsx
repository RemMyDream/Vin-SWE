import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { UserRole } from '../../types/UserType';
import './ChatbotWidget.css';
import { chatApi } from '../../services/api';

interface ChatReply {
    reply: string;
    action: 'allow' | 'emergency' | 'refuse' | 'blocked';
}

interface ChatMessage {
    id: string;
    sender: 'user' | 'ai';
    text: string;
    timestamp: Date;
    action?: ChatReply['action'];
}

interface ChatbotWidgetProps {
    userRole?: UserRole | null;
    isAuthenticated?: boolean;
    position?: 'fixed' | 'inline';
    className?: string;
    placeholder?: string;
}

interface ConversationProps {
    role: UserRole | null;
    patientId: number | null;
    visible: boolean;
    placeholder: string;
}

function chatError(error: unknown): string {
    if (axios.isAxiosError(error)) {
        const response = error.response;
        if (response?.status === 429) {
            const seconds = Number(response.headers?.['retry-after']);
            return Number.isSafeInteger(seconds) && seconds > 0
                ? `Bạn gửi quá nhiều tin nhắn. Vui lòng thử lại sau ${seconds} giây.`
                : 'Bạn gửi quá nhiều tin nhắn. Vui lòng thử lại sau.';
        }
        if (response?.status === 503) return 'Trợ lý tạm ngừng hoạt động. Vui lòng thử lại sau.';
        if (response?.status === 422) return 'Vui lòng kiểm tra độ dài và nội dung tin nhắn.';
    }
    return 'Không nhận được phản hồi. Vui lòng kiểm tra kết nối và thử lại.';
}

function Conversation({ role, patientId, placeholder, visible }: ConversationProps) {
    const [messages, setMessages] = useState<ChatMessage[]>([]);
    const [currentMessage, setCurrentMessage] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const messagesRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const list = messagesRef.current;
        if (!visible || !list) return;
        const last = list.lastElementChild;
        if (!isLoading && messages[messages.length - 1]?.action === 'emergency' && last instanceof HTMLElement) {
            list.scrollTop = Math.max(0, last.offsetTop - 8);
        } else {
            list.scrollTop = list.scrollHeight;
        }
    }, [messages, isLoading, visible]);

    useEffect(() => {
        if (role !== 'PATIENT') return;
        let active = true;
        chatApi.getHistory(0, 50).then(({ data }) => {
            if (!active) return;
            const history: ChatMessage[] = data.slice().reverse().map(
                (item: { chat_id: number; role: string; text: string; timestamp: string }) => ({
                    id: `db-${item.chat_id}`,
                    sender: item.role === 'user' ? 'user' : 'ai',
                    text: item.text,
                    timestamp: new Date(item.timestamp),
                })
            );
            setMessages(prev => prev.length ? prev : history);
        }).catch(() => {
            if (active) setError('Không tải được lịch sử trò chuyện.');
        });
        return () => { active = false; };
    }, [role]);

    const sendMessage = async () => {
        const message = currentMessage.trim();
        if (!message || isLoading) return;
        const userMessage: ChatMessage = {
            id: `${Date.now()}-user`,
            sender: 'user',
            text: message,
            timestamp: new Date()
        };
        setMessages(prev => [...prev, userMessage]);
        setCurrentMessage('');
        setIsLoading(true);
        setError(null);

        try {
            const { data }: { data: ChatReply } = await (
                role === 'PATIENT' ? chatApi.sendPatient(message) :
                role !== null ? chatApi.sendStaff(patientId ?? undefined, message) :
                chatApi.sendPublic(message)
            );
            if (data.action !== 'emergency' && (typeof data.reply !== 'string' || !data.reply.trim())) {
                setError('Trợ lý chưa trả lời được. Vui lòng thử lại sau.');
                return;
            }
            const aiMessage: ChatMessage = {
                id: `${Date.now()}-ai`,
                sender: 'ai',
                text: typeof data.reply === 'string' ? data.reply : '',
                action: data.action,
                timestamp: new Date()
            };
            setMessages(prev => [...prev, aiMessage]);
        } catch (err) {
            setError(chatError(err));
        } finally {
            setIsLoading(false);
        }
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
            e.preventDefault();
            sendMessage();
        }
    };

    return (
        <>
            <div className="chatbot-messages" ref={messagesRef}>
                <div className="chatbot-message chatbot-message-ai">
                    <div className="chatbot-message-content">
                        Bạn có thể hỏi về giờ làm việc, dịch vụ và cách đặt lịch khám. Vui lòng không gửi thông tin cá nhân hoặc hồ sơ bệnh án.
                    </div>
                </div>
                {messages.map(message => (
                    <div key={message.id} className={`chatbot-message chatbot-message-${message.sender}`}>
                        {message.action === 'emergency' ? (
                            <div className="chatbot-emergency" role="alert">
                                <a href="tel:115">Gọi cấp cứu 115</a>
                                {message.text}
                            </div>
                        ) : (
                            <div className="chatbot-message-content">{message.text}</div>
                        )}
                        <div className="chatbot-message-time">
                            {message.timestamp.toLocaleTimeString('vi-VN', {
                                hour: '2-digit',
                                minute: '2-digit'
                            })}
                        </div>
                    </div>
                ))}
                {isLoading && (
                    <div className="chatbot-message chatbot-message-ai">
                        <div className="chatbot-message-content chatbot-typing" role="status" aria-label="Đang chờ trả lời">
                            <span></span>
                            <span></span>
                            <span></span>
                        </div>
                    </div>
                )}
            </div>
            {error && <div className="chatbot-error" role="alert">{error}</div>}
            <div className="chatbot-disclaimer">
                Trợ lý không thay thế bác sĩ. Khi cần cấp cứu tại Việt Nam, hãy gọi{' '}
                {error || isLoading ? <a href="tel:115">115</a> : '115'}.
            </div>
            <div className="chatbot-input">
                <textarea
                    value={currentMessage}
                    onChange={e => setCurrentMessage(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder={placeholder}
                    aria-label="Tin nhắn"
                    maxLength={2000}
                    disabled={isLoading}
                    rows={1}
                    className="chatbot-textarea"
                />
                <button
                    onClick={sendMessage}
                    disabled={isLoading || !currentMessage.trim()}
                    className="chatbot-send-btn"
                    aria-label="Gửi tin nhắn"
                >
                    Gửi
                </button>
            </div>
        </>
    );
}

const ChatbotSession: React.FC<ChatbotWidgetProps> = ({
    userRole = null,
    isAuthenticated = false,
    position = 'fixed',
    className = '',
    placeholder = 'Nhập câu hỏi của bạn...'
}) => {
    const [isOpen, setIsOpen] = useState(false);
    const [selectedPatientId, setSelectedPatientId] = useState('');
    const [session, setSession] = useState(0);
    const role = isAuthenticated ? userRole : null;
    const isStaff = role === 'DOCTOR' || role === 'CLINIC_STAFF' || role === 'ADMIN';
    const id = Number(selectedPatientId);
    const patientId = isStaff && Number.isSafeInteger(id) && id > 0 ? id : null;

    const content = (
        <>
            {isStaff && (
                <div className="chatbot-patient-selector">
                    <div className="chatbot-patient-input-row">
                        <label htmlFor="patient-id-input">Mã bệnh nhân (tùy chọn)</label>
                        <input
                            id="patient-id-input"
                            aria-describedby="chatbot-patient-hint"
                            type="number"
                            min="1"
                            value={selectedPatientId}
                            onChange={e => setSelectedPatientId(e.target.value)}
                            placeholder="Nhập mã..."
                            className="chatbot-patient-id-input"
                        />
                    </div>
                    <div id="chatbot-patient-hint">
                        Mã chỉ dùng để tách cuộc trò chuyện. Trợ lý không truy cập bệnh án.
                    </div>
                    {selectedPatientId && patientId === null && (
                        <div className="chatbot-patient-error">Mã không hợp lệ. Câu hỏi sẽ được gửi không kèm mã.</div>
                    )}
                </div>
            )}
            <Conversation
                key={`${session}:${selectedPatientId}`}
                role={role}
                patientId={patientId}
                visible={position === 'inline' || isOpen}
                placeholder={placeholder}
            />
        </>
    );

    if (position === 'inline') {
        return <div className={`chatbot-inline ${className}`}>{content}</div>;
    }

    return (
        <>
            <button
                className={`chatbot-toggle ${isOpen ? 'chatbot-toggle-open' : ''}`}
                onClick={() => setIsOpen(!isOpen)}
                aria-label={isOpen ? 'Đóng trợ lý' : 'Mở trợ lý'}
                aria-expanded={isOpen}
            >
                {isOpen ? 'Đóng' : 'Chat'}
            </button>
            <div className="chatbot-window" hidden={!isOpen}>
                <div className="chatbot-header">
                    <div className="chatbot-header-info">
                        <h4>Trợ lý phòng khám</h4>
                    </div>
                    <div className="chatbot-header-actions">
                        <button
                            onClick={() => setSession(prev => prev + 1)}
                            className="chatbot-action-btn"
                        >
                            Tải lại
                        </button>
                        <button
                            onClick={() => setIsOpen(false)}
                            className="chatbot-action-btn"
                        >
                            Đóng
                        </button>
                    </div>
                </div>
                {content}
            </div>
        </>
    );
};

const ChatbotWidget: React.FC<ChatbotWidgetProps> = props => {
    const sessionKey = props.isAuthenticated
        ? `${props.userRole}:${localStorage.getItem('user_id')}`
        : 'public';
    return <ChatbotSession key={sessionKey} {...props} />;
};

export default ChatbotWidget;
