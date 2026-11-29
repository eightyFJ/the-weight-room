# Starts one standalone llama-server on 127.0.0.1:8091 for a benchmark model: 98,304 context, all layers on the
# GPU, one slot, the same flags used for the published runs. Set LLAMA_SERVER to your llama-server binary and
# BENCH_MODELS to the folder holding the GGUF files (names below), or edit the paths.
#   .\bench-server.ps1 -Name qwen3.8-27b -Extra "--spec-type draft-mtp --spec-draft-n-max 3"
# The published runs used -Extra "--spec-type draft-mtp --spec-draft-n-max 3" for qwen3.8-27b and bonsai-2.5-27b
# (Bonsai's 262K setups: -Ctx 262144 -Extra "--spec-type draft-mtp --spec-draft-n-min 0 --spec-draft-n-max 3 --spec-draft-p-min 0.1"),
# and -Extra "--cache-ram 0" for gemma-4-31b. Arete and Inkling ran with their vision projectors loaded, as here.
param([Parameter(Mandatory)][string]$Name, [int]$Ctx = 98304, [string]$Extra = "")
$exe = if ($env:LLAMA_SERVER) { $env:LLAMA_SERVER } else { "llama-server" }
$M = if ($env:BENCH_MODELS) { $env:BENCH_MODELS } else { "." }
$common = @("--alias", $Name, "--host", "127.0.0.1", "--port", "8091", "--jinja", "--n-gpu-layers", "all", "--fit", "off",
            "--parallel", "1", "--ctx-size", "$Ctx", "--log-colors", "off")
switch ($Name) {
  "qwen3.8-27b"    { $m = @("--model", "$M\Qwen3.8-27B-UD-Q4_K_M.gguf", "--cache-type-k", "q8_0", "--cache-type-v", "q8_0",
                            "--temp", "1.0", "--top-k", "20", "--top-p", "0.95", "--min-p", "0.0") }
  "gpt-oss-20b"    { $m = @("--model", "$M\gpt-oss-20b-mxfp4.gguf", "--chat-template-file", "$PSScriptRoot\templates\gpt-oss-20b.jinja",
                            "--temp", "1.0", "--top-p", "1.0", "--top-k", "0", "--min-p", "0.0") }
  "gemma-4-31b"    { $m = @("--model", "$M\gemma-4-31B-it-Q4_K_M.gguf", "--cache-type-k", "q8_0", "--cache-type-v", "q8_0",
                            "--temp", "1.0", "--top-k", "64", "--top-p", "0.95", "--min-p", "0.0") }
  "bonsai-2.5-27b" { $m = @("--model", "$M\Ternary-Bonsai-2.5-27B-Q2_0-mtp.gguf", "--cache-type-k", "q8_0", "--cache-type-v", "q8_0",
                            "--temp", "1.0", "--top-k", "20", "--top-p", "0.95", "--min-p", "0.0") }
  "arete-27b"      { $m = @("--model", "$M\Arete-27B-MTP-Q4_K_M.gguf", "--mmproj", "$M\mmproj-NousResearch_Arete-27B-f16.gguf",
                            "--cache-type-k", "q8_0", "--cache-type-v", "q8_0", "--spec-type", "draft-mtp", "--spec-draft-n-max", "3",
                            "--temp", "1.0", "--top-k", "20", "--top-p", "0.95", "--min-p", "0.0") }
  "inkling-2-mini" { $m = @("--model", "$M\Inkling-2-Mini-UD-Q4_K_XL.gguf", "--mmproj", "$M\mmproj-F16.gguf",
                            "--temp", "1.0", "--top-p", "1.0", "--top-k", "0", "--min-p", "0.0") }
  default { throw "unknown model $Name (add a case for it)" }
}
$x = if ($Extra) { $Extra -split " " } else { @() }
& $exe @common @m @x
