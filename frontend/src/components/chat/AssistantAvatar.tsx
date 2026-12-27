import Image from "next/image";

/** 어시스턴트 메시지 왼쪽에 붙는 마스코트 아바타 */
export function AssistantAvatar() {
  return (
    <div className="mt-0.5 h-9 w-9 shrink-0 overflow-hidden rounded-full bg-accent">
      <Image src="/bbq-mascot.png" alt="" width={36} height={36} className="object-cover" />
    </div>
  );
}
