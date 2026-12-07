# Contributing

Thanks for helping. Everything about how this project is built is in
[`Development/`](Development/README.md):

- [Coding standards](Development/Coding-Standards.md): Python, roboBASIC, the move library,
  web pages, data and docs
- [Testing](Development/Testing.md): the minimum for each kind of change, and the checklist
  before anything runs on a real robot
- `Development/check_all.py`: run it before you call a change done.

**Adding a robot or an add-on** is the easiest way in: make it on your own PC with the Control
Room (its **＋ Add a robot** box; a part as an `addon.json` in the robot's `Addons/`), check it, and
send it as a pull request. Step by step: [`Product/Guide.md`](Product/Guide.md).

**Before you start:** a bug, a small idea or a safety worry is a GitHub issue (its forms ask for
what's needed); **a feature or a big change is a proposal first**
([`Development/Proposals/`](Development/Proposals/README.md)), agreed before anyone builds it.
What the project already does: [`Product/Features.md`](Product/Features.md).

**How a change gets in:** by a pull request from a fork or a branch; nothing is pushed to `main`
directly, the maintainer's own changes included. The three checks (Windows, macOS, Linux) must pass,
the maintainer is asked to review every one (`.github/CODEOWNERS`) and merges it (squash merges only).

**The three rules that matter most:**
1. **Every robot move comes from the move library**, balance-checked; programs that move the
   robot are generated, not hand-edited.
2. **Say how it was tested:** PC-tested, simulated or robot-tested, with a date.
3. **Safety on the real robot:** an all-off within reach, the robot held or on a towel for new
   moves, polarity checked before power.
