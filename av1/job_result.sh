#!/bin/bash
# Job summary of a Cleanup, Check or Build job (SVT-AV1 or SVT-AV2): PASS, or FAIL with the errors and the last
# lines of the output of the main step (which tees its output to $RUNNER_TEMP/step.log, or the log given).
#   bash ci/av1/job_result.sh <job status> "<job title>" [build|-] [log file]
STATUS=$1; TITLE=$2; KIND=${3:-}
LOG=${4:-${RUNNER_TEMP:-/tmp}/step.log}
{
  case "$STATUS" in
    success) echo "## ✅ PASS: $TITLE" ;;
    cancelled) echo "## ⏹️ CANCELLED: $TITLE" ;;
    *) echo "## ❌ FAIL: $TITLE" ;;
  esac
  if [ "$KIND" = build ] && git rev-parse HEAD > /dev/null 2>&1; then
    echo
    git log -1 --format='SVT-AV1 `%h` %s (%cs)'
    [ -z "${SVT_REF:-}" ] || [ "$SVT_REF" = "$(git rev-parse HEAD)" ] || echo "(from \`$SVT_REF\`)"
  fi
  if [ "$STATUS" != success ] && [ -s "$LOG" ]; then
    err=$(grep -E -i '(^|[^-])(error|fatal|undefined reference|no such file)' "$LOG" | grep -v -E -- '-Werror -W|FLAGS=' | head -20)
    if [ -n "$err" ]; then echo; echo "**Errors**"; echo '```'; echo "$err"; echo '```'; fi
    echo; echo "**Last lines of the output**"; echo '```'; grep -v '^[[:space:]]*$' "$LOG" | tail -n 30; echo '```'
  fi
} >> "${GITHUB_STEP_SUMMARY:-/dev/stdout}"
exit 0
