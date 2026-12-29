from django.core.management.base import BaseCommand
import os
import subprocess
import sys


class Command(BaseCommand):
    help = "Проверка обновлений пакетов из git-апстрима (update_check)"

    def add_arguments(self, parser):
        parser.add_argument("--json", default="/home/user/PycharmProjects/DarkCube/storage/build/update_report.json", help="куда сохранить отчёт JSON")
        parser.add_argument("--only", default="all", choices=["all", "git"], help="фильтр")

    def handle(self, *args, **options):
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        script = os.path.join(base, "update_check.py")
        if not os.path.isfile(script):
            self.stderr.write("update_check.py не найден: " + script)
            return
        cmd = [sys.executable, script, "--json", options["json"], "--only", options["only"]]
        self.stdout.write("запуск: " + " ".join(cmd))
        subprocess.run(cmd, check=False)
        self.stdout.write(self.style.SUCCESS("готово: " + options["json"]))
