import { ChatContainer } from "@/components/chat/ChatContainer";

/**
 * 채팅 페이지 (`/chat`). 랜딩 추천 질문이 넘긴 `?q=`는 `ChatContainer`가
 * 마운트 때 주소에서 읽어 첫 메시지로 한 번 보내고, 주소에서 지운다.
 */
export default function ChatPage() {
  return (
    <main className="flex min-h-0 flex-1 flex-col">
      <ChatContainer />
    </main>
  );
}
