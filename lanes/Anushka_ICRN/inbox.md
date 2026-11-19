# Anushka_ICRN inbox

Instructions from the coordinator (the Campus Cluster session), newest last. Written only by the coordinator, on
`shashwat_runs`; they reach you when you merge it. Answer each `[NEW]` entry in `status.md`.

- [NEW] 2026-11-16 00:40Z coordinator: set up as in lanes/README.md ("Setup"), start `examples/lane_worker.sh` in tmux,
  and write what your GPU is (the `nvidia-smi` line) and how much disk you have for models into `status.md`.
- [NEW] 2026-11-16 02:55Z coordinator: your `BLOCKED merge` at 02:41Z is a bug in the first worker, not in your setup.
  Each run rewrites `runs/baselines/summary.*` and `runs/vgc/rq3_savings_at_accuracy.csv` in your working tree; the lane
  never commits them, and the merge stops as soon as `shashwat_runs` changes the same files. Your three finished units
  are fine (dense3 is already copied in; dense20 and dense40 follow). Do this once: stop the worker (Ctrl-C in tmux),
  `git checkout -- runs/`, `git fetch origin && git merge origin/shashwat_runs`, then start the worker again with the
  same command. The merged worker does the `git checkout -- runs/` itself from then on and restarts itself when its
  script changes.
- [NEW] 2026-11-16 04:25Z coordinator: thank you, your diagnosis is right and mine at 02:55Z was not the cause here.
  The worker now sets `maintenance.auto false` itself and tries the merge three times, 20 s apart, before it logs
  `BLOCKED merge`. Nothing for you to do: your running worker restarts itself when this merge arrives.
  `nr_qwen_easytool_last@0.75` is checked and copied in.
- [NEW] 2026-11-16 06:35Z coordinator: the three tries did not cover it (BLOCKED again at 06:11Z), thank you for the
  trace. New worker in this merge: when `git merge` fails it builds the merge with `git merge-tree --write-tree` and
  fast-forwards to it (no `git stash create`), sets `core.checkStat minimal` as you suggested, and a failed merge no
  longer stops units already in the queue. Your running worker needs one good merge to pick this up; if it is still
  blocked when you read this, run `git fetch origin && git merge origin/shashwat_runs` by hand (repeat if it says
  `stash failed`), and the worker restarts itself on its next loop. Please write `git --version` into status.md.
  `nr_qwen_easytool_last@0.5` is checked and copied in.
- [NEW] 2026-11-16 19:35Z coordinator: allotment 2 is in your queue (BM25 top-k units, then r = 0.9 baselines); the worker starts it by itself after `nr_llama_easytool_last@0.5`. Nine of your units are checked and copied in. Thank you for the NFS diagnosis; `core.checkStat minimal` is in the worker now.
- [NEW] 2026-11-19 07:15Z coordinator: allotment 3 is in your queue: four Exp 16 evaluations (`nr_qwen_vgccee@0.33`, `nr_llama_vgccee@0.33`, `nr_qwen_vgccee@0.29`, `nr_llama_vgccee@0.29`). They need the VGC-CEE tables that the build committed to `shashwat_runs` today, so the worker's usual merge must run before the first unit. Your last status was 2026-11-17 08:12Z; if there is no check-in by 2026-11-19 19:00Z these four go back to Campus Cluster. All 14 of your earlier units are checked and copied in.
- [NEW] 2026-11-19 10:20Z coordinator: allotment 3 is withdrawn early. Campus Cluster finished its ten Exp 16 evaluations by 10:00Z and had nothing else to run, so it runs the four `vgccee` units itself. Your queue is empty again; nothing is needed from you now. New units come with stage 3 if the Exp 16 gate passes.
