// DeepSeek execution discipline extension.
// Injects tool-batching and concise-reasoning guidance into the system prompt
// only when the active model is a DeepSeek model, cutting per-step thinking
// and roundtrip TTFT without affecting other models.

import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

const SECTION_KEY = "deepseek_execution_discipline";

const DEEPSEEK_GUIDANCE = [
	"- Batch all independent `read`, `grep`, and inspection calls into one parallel turn instead of running them one per turn.",
	"- Chain short, related read-only shell commands with `&&` or `;` rather than making separate tool calls.",
	"- Keep per-step reasoning brief and decisive; do not re-read files or re-verify results already in context.",
	"- When running inside bb, delegate parallel work via `bb thread` or `.bb/workflows/` instead of blocking sequential `pi-subagents` calls.",
].join("\n");

function isDeepSeekModel(model: { id?: string; provider?: string } | undefined): boolean {
	if (!model) return false;
	const id = (model.id ?? "").toLowerCase();
	const provider = (model.provider ?? "").toLowerCase();
	return provider === "deepseek" || id.includes("deepseek");
}

export default function deepseekExecutionDiscipline(pi: ExtensionAPI) {
	pi.on("before_agent_start", (event, ctx) => {
		const sections = event.systemPromptOptions?.sections;
		if (!sections) return;
		if (isDeepSeekModel(ctx?.model)) {
			sections[SECTION_KEY] = DEEPSEEK_GUIDANCE;
		} else {
			delete sections[SECTION_KEY];
		}
	});
}
