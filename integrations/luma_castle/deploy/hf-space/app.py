import os
import gradio as gr
import spaces
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = os.getenv("MODEL_ID", "Qwen/Qwen2.5-1.5B-Instruct")
MAX_CONTEXT_MESSAGES = max(2, min(int(os.getenv("MAX_CONTEXT_MESSAGES", "16")), 32))
MAX_INPUT_TOKENS = max(512, min(int(os.getenv("MAX_INPUT_TOKENS", "4096")), 8192))
MODEL_TOKEN = os.getenv("HF_TOKEN", "").strip() or None
WORKER_USERNAME = os.getenv("WORKER_USERNAME", "").strip()
WORKER_PASSWORD = os.getenv("WORKER_PASSWORD", "").strip()

if not WORKER_USERNAME or len(WORKER_PASSWORD) < 20:
    raise RuntimeError(
        "Set Space Secrets WORKER_USERNAME and WORKER_PASSWORD (at least 20 characters) "
        "to protect this public Gradio inference endpoint."
    )

print(f"Loading model {MODEL_ID} onto the ZeroGPU CUDA device")
tokenizer = AutoTokenizer.from_pretrained(
    MODEL_ID, token=MODEL_TOKEN, trust_remote_code=False
)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    token=MODEL_TOKEN,
    torch_dtype=torch.float16,
    low_cpu_mem_usage=True,
    trust_remote_code=False,
).to("cuda")
model.eval()


def _normalize_history(history):
    messages = []
    for item in (history or [])[-MAX_CONTEXT_MESSAGES:]:
        if isinstance(item, dict) and item.get("role") in ("user", "assistant"):
            content = item.get("content", "")
            if isinstance(content, str) and content.strip():
                messages.append({"role": item["role"], "content": content})
    return messages


def _gpu_duration(message, history, system_prompt, temperature, max_new_tokens):
    # Estimate enough execution time for larger responses without reserving
    # the maximum worker window for every short prompt.
    requested_tokens = max(32, min(int(max_new_tokens), 2048))
    return min(180, max(35, 28 + int(requested_tokens * 0.045)))


@spaces.GPU(duration=_gpu_duration)
def generate_reply(message, history, system_prompt, temperature, max_new_tokens):
    message = str(message or "").strip()
    if not message:
        return history or [], ""

    messages = []
    if system_prompt and str(system_prompt).strip():
        messages.append({"role": "system", "content": str(system_prompt)[:16000]})
    messages.extend(_normalize_history(history))
    messages.append({"role": "user", "content": message})

    if hasattr(tokenizer, "apply_chat_template") and tokenizer.chat_template:
        prompt = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
    else:
        prompt = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in messages) + "\nASSISTANT:"
    inputs = tokenizer(
        prompt, return_tensors="pt", truncation=True, max_length=MAX_INPUT_TOKENS
    ).to("cuda")

    temp = float(temperature)
    token_limit = max(32, min(int(max_new_tokens), 2048))
    generation_options = {
        "max_new_tokens": token_limit,
        "pad_token_id": tokenizer.eos_token_id,
        "eos_token_id": tokenizer.eos_token_id,
        "use_cache": True,
    }
    if temp <= 0.01:
        generation_options["do_sample"] = False
    else:
        generation_options.update({
            "do_sample": True,
            "temperature": max(0.05, min(temp, 2.0)),
            "top_p": 0.9,
        })

    with torch.inference_mode():
        output = model.generate(**inputs, **generation_options)
    prompt_length = inputs["input_ids"].shape[1]
    answer = tokenizer.decode(output[0][prompt_length:], skip_special_tokens=True).strip()
    updated = _normalize_history(history)
    updated.extend([
        {"role": "user", "content": message},
        {"role": "assistant", "content": answer},
    ])
    return updated, ""


with gr.Blocks(theme=gr.themes.Base(), title=f"{MODEL_ID} · Cloud model") as demo:
    gr.Markdown(f"# {MODEL_ID}\nPrivate inference endpoint for LUMA CASTLE.")
    chatbot = gr.Chatbot(type="messages", height=500, label="Conversation")
    message = gr.Textbox(label="Message", placeholder="Send a message…")
    system_prompt = gr.Textbox(value="", visible=False)
    with gr.Row():
        temperature = gr.Slider(0, 2, value=0.7, step=0.1, label="Temperature")
        max_new_tokens = gr.Slider(32, 2048, value=512, step=32, label="Maximum new tokens")
    submit = gr.Button("Generate", variant="primary")
    submit.click(
        generate_reply,
        inputs=[message, chatbot, system_prompt, temperature, max_new_tokens],
        outputs=[chatbot, message],
        api_name="chat",
    )
    message.submit(
        generate_reply,
        inputs=[message, chatbot, system_prompt, temperature, max_new_tokens],
        outputs=[chatbot, message],
        api_name="chat_submit",
    )

demo.queue(default_concurrency_limit=1).launch(auth=(WORKER_USERNAME, WORKER_PASSWORD))
