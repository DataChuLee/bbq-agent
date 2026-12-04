"use client";

import { ManualCheckpoint } from "@/types/chat";
import { AssistantAvatar } from "./AssistantAvatar";

interface ManualCheckpointCardProps {
  checkpoint: ManualCheckpoint;
  isResuming: boolean;
  onResume: () => void;
}

export function ManualCheckpointCard({
  checkpoint,
  isResuming,
  onResume,
}: ManualCheckpointCardProps) {
  return (
    <div className="flex items-start gap-3">
      <AssistantAvatar />
      <article className="w-full max-w-[82%] overflow-hidden rounded-2xl rounded-tl-md border border-line bg-white">
        <p className="bg-accent-yellow px-4 py-2 text-[13px] font-bold text-foreground">
          직접 해주셔야 해요
        </p>
        <div className="px-4 py-4">
          <h3 className="text-base font-bold text-foreground">
            브라우저에서 로그인을 마쳐 주세요
          </h3>
          <p className="mt-1.5 text-sm leading-6 text-muted">
            {checkpoint.message ||
              "열린 BBQ 브라우저에서 로그인과 주소 선택을 마친 뒤 아래 버튼을 눌러주세요."}
          </p>
          <button
            type="button"
            onClick={onResume}
            disabled={isResuming}
            className="mt-4 h-11 rounded-lg bg-accent px-5 text-sm font-bold text-white transition-colors hover:bg-accent-deep disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isResuming ? "이어서 준비하는 중" : "완료했어요"}
          </button>
        </div>
      </article>
    </div>
  );
}
