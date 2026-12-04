"""Edit these settings to choose the data, model, budget, and saved evidence."""

from pathlib import Path

# "train": learn rules on selected training cases.
# "inference": retrieve learned rules from the selected Train run.
# "inference_only": three fixed examples; no retrieval or separate diagnosis.
# Launch every mode with python main.py.
MODE = "train"


# Supported datasets: nl2sva_human, nl2sva_machine, nl2sva_opencore, nl2sva_block.
# nl2sva_block (Data/nl2sva_block.csv): 28 open-source designs, 813 PROVEN targets.
#   Its testbench column names clean TB files under Data/<design>/tb/; they are
#   read at load time. Each design supplies its own clock/reset statement
#   template (new_agent/block_dataset.py). Formal checking reuses the native
#   NL2SVA-Machine Tcl/evaluator and requires PEC_CONTEXT_MODE="expanded_names".
#   The one PROVEN_IMMEDIATE row is excluded; case IDs keep their CSV positions.
DATASET = "nl2sva_block_hard"
REPO_ROOT = Path(__file__).resolve().parent.parent
DATASET_PATHS = {
    "nl2sva_human": REPO_ROOT / "FVEval" / "data_nl2sva" / "data" / "nl2sva_human.csv",
    "nl2sva_machine": REPO_ROOT / "FVEval" / "data_nl2sva" / "data" / "nl2sva_machine.csv",
    "nl2sva_opencore": REPO_ROOT / "FVEval" / "data_1k" / "module_sva_nl_manual_editing.csv",
    "nl2sva_block": REPO_ROOT / "Data" / "nl2sva_block.csv",
    "nl2sva_block_hard": REPO_ROOT / "Data" / "nl2sva_block_hard.csv",
}
DATASET_PATH = DATASET_PATHS.get(DATASET)

# Nonempty IDs run exactly these cases, in this order, under the selected MODE.
# []: train uses the split; inference uses held-out cases from its Train source;
# inference_only runs the full dataset. Explicit inference IDs may overlap Train
# cases for diagnostic reruns; the overlap is recorded in run_metadata.json.
# These numbers are not physical CSV line numbers or source task_id values.
CASE_IDS = []
# True keeps // and /* */ comments in every LLM's testbench/module context.
# False removes them from prompt copies; formal checking uses the original source.
LLM_TESTBENCH_COMMENTS_VISIBLE = True

# Used only when MODE = "train" and CASE_IDS = [].
# Training count = int(total cases * TRAIN_FRACTION); both parts must be nonempty.
TRAIN_FRACTION = 0.8

# Keep this seed and the CSV unchanged to reproduce the same split.
SPLIT_SEED = 100

# One model for every LLM call in the experiment:
#   Training: assertion generator + rule generator (includes diagnosis).
#   Inference: assertion generator + selector.
MODEL = "gpt-5.6-terra"

# Enabled model IDs and API keys:
#   gpt-5.6-terra                         -> OPENAI_API_KEY
#   kimi-k3.1-pro / kimi-k3.1-pro-highspeed -> MOONSHOT_API_KEY
#   deepseek-v4-pro / deepseek-flash       -> DEEPSEEK_API_KEY
#   claude-sonnet-5-5 / claude-opus-5-5    -> ANTHROPIC_API_KEY
# Claude uses the native Messages API; install: pip install --upgrade "anthropic>=1.0"
# Optional ANTHROPIC_WORKSPACE_ID selects a workspace for unscoped Claude keys.

# MODEL_REASONING_EFFORT accepts the following values (no silent remapping):
#   gpt-5.6-terra: None, "none", "low", "medium", "high", "xhigh", "max"
#       API keyword: reasoning={"effort": value}; provider default: "medium".
#   kimi-k3.1-pro / kimi-k3.1-pro-highspeed: None, "low", "high", "max"
#       API keyword: reasoning_effort=value; provider default: "max".
#   deepseek-v4-pro / deepseek-flash: None, "low", "high", "max"
#       API keyword: reasoning_effort=value, plus thinking={"type":"enabled"}
#       in extra_body when effort is explicit; provider default: "high".
#   claude-sonnet-5-5 / claude-opus-5-5: None, "low", "medium", "high", "xhigh", "max"
#       API keyword: output_config={"effort": value}; defaults: Sonnet "high", Opus "medium".
# None omits the effort field. The string "none" is only enabled for Terra.
# "high" is supported across the listed models, but does not mean equal compute.
MODEL_REASONING_EFFORT = "high"

# MODEL_MAX_OUTPUT_TOKENS is a positive integer within the provider's limit:
#   OpenAI -> max_output_tokens; Kimi -> max_completion_tokens;
#   DeepSeek -> max_tokens; native Claude -> max_tokens.
# None omits the limit for OpenAI/Kimi/DeepSeek. Claude REQUIRES an explicit value.
# 32768 is a common comparison cap, including thinking and final-answer tokens.
MODEL_MAX_OUTPUT_TOKENS = None

# Network timeout for each model request. SDK automatic retries are disabled.
# Streaming calls may take longer while the provider continues sending events.
MODEL_REQUEST_TIMEOUT_SECONDS = 600

# Total assertion attempts: 10 = initial generation + at most nine revisions.
MAX_ROUNDS = 10

# Requested Jasper timeout for native launchers that expose a timeout setting.
# An unmodified launcher's fixed limit (e.g. 60 s) remains authoritative.
JASPER_TIMEOUT_SECONDS = 300

# Retained training compatibility setting; inference uses model-selected relevance.
CONFIDENCE_THRESHOLD = 0.2

# Every invocation creates a separate experiment directory here.
RUNS_DIR = Path(__file__).resolve().parent / "runs"

# Used only by MODE = "inference". Ignored by train.
# None selects the most recently completed compatible Train run.
# An absolute path or a directory name relative to RUNS_DIR selects one run.
# This run defines the default held-out selection. It also supplies retrieval
# unless KNOWLEDGE_SOURCE_DIRS explicitly replaces the retrieval sources.
TRAINING_RUN_DIR = None

# Optional EXCLUSIVE retrieval sources for MODE = "inference" only.
# [] or None uses TRAINING_RUN_DIR as before. A nonempty list REPLACES that
# retrieval bank: ONLY listed runs participate. Names are relative to RUNS_DIR;
# absolute paths also work. The selected sources supply BOTH example and
# diagnosis/rule retrieval, with one global TOP_K_CASES and three-example limit.
# TRAINING_RUN_DIR still determines target held-out cases; it is NOT retrieved
# when this list is nonempty unless explicitly included in the list.
# Example: ["Train_..._nl2sva_human", "Train_..._nl2sva_machine"]
KNOWLEDGE_SOURCE_DIRS = []

# Retrieve passed cases with recorded guidance from all training rounds.
TOP_K_CASES = 8
# Select this many diagnoses/rules, or the whole pool when it contains fewer.
TOP_K_DIAGNOSES = 5
TOP_K_RULES = 5
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# True additionally writes readable debug_trace.txt files.
# Final scores and learned-rule evidence are saved regardless of this setting.
# Formal work is temporary; tool-error details are appended to debug_trace.txt.
SAVE_DEBUG_TRACES = True

# Expand TB signal names and bind known integral parameters in native PEC inputs.
# A server-verified pec_interface_probe.json also enables typed signal entries
# (strongly recommended for nl2sva_block, whose signals are mostly multi-bit).
# "legacy" keeps the native name-only inputs for baseline comparisons.
# nl2sva_block requires "expanded_names".
PEC_CONTEXT_MODE = "expanded_names"
PEC_CONTEXT_MODULE = None

# Pyslang establishes SVA grouping. Unsupported translations use original source.
ASSERTION_TREE_PARSER = "pyslang"








