"""12/23 07:07 予約係が同じ時刻に2つ起動し、後の回が前の回の記録を見ないまま動いて、記録の保存で失敗した（akari-auto run 51182278570）。
後の回は起動した時の古い中身を読むので、同じ枠を二重に予約するおそれもあった → 動く前に main の最新を取り込む。
GitHub Actions の中だけで動く。取り込めない時は知らせて、そのまま続ける。"""
import os
import subprocess


def saishin():
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    r = subprocess.run(["git", "-c", "user.name=book", "-c", "user.email=book@users.noreply.github.com",
                        "pull", "--rebase", "--autostash", "-q", "origin", "main"], cwd=root, capture_output=True, text=True, timeout=120)
    if r.returncode:
        subprocess.run(["git", "rebase", "--abort"], cwd=root, capture_output=True)
        print("最新の取り込みができなかった（起動した時の中身で続ける）", r.stderr[-300:])
