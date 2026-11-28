"""Sinh trang lo trinh phan 2 tu bai trong database."""

from django.core.management.base import BaseCommand

from judge.models import Problem, ProblemType

NHOM = [
    ('implementation',      'Implementation'),
    ('math',                'Mathematics'),
    ('strings',             'Strings'),
    ('sorting-searching',   'Sorting and Searching'),
    ('greedy',              'Greedy'),
    ('brute-force',         'Brute Force'),
    ('data-structures',     'Data Structures'),
    ('dynamic-programming', 'Dynamic Programming'),
    ('graph-theory',        'Graphs'),
]


class Command(BaseCommand):
    help = 'Sinh templates/practice/_phan2.html'

    def add_arguments(self, parser):
        parser.add_argument('--moi-nhom', type=int, default=10)

    def handle(self, *a, **opt):
        n = opt['moi_nhom']
        da_dung = set()
        khoi = []

        for ten, nhan in NHOM:
            try:
                ct = ProblemType.objects.get(name=ten)
            except ProblemType.DoesNotExist:
                self.stdout.write('bo qua %s (khong co)' % ten)
                continue

            ds = list(Problem.objects.filter(is_public=True, types=ct)
                      .exclude(code__in=da_dung)
                      .order_by('points', 'code')
                      .values_list('code', 'name', 'points'))
            if not ds:
                continue

            # Lay n bai trai deu tu de den kho
            if len(ds) <= n:
                chon = ds
            else:
                buoc = (len(ds) - 1) / (n - 1)
                chon = [ds[round(i * buoc)] for i in range(n)]

            for c, _, _ in chon:
                da_dung.add(c)
            khoi.append((nhan, chon))

        dong = ['<p>Each topic has %d problems, ordered from easier to harder. '
                'Finish one topic before moving to the next.</p>' % n]
        stt = 0
        for nhan, chon in khoi:
            dong.append('<h3>%s (%d)</h3>' % (nhan, len(chon)))
            dong.append('<ol start="%d">' % (stt + 1))
            for code, name, pts in chon:
                stt += 1
                dong.append(
                    '  <li><a href="/problem/%s">%s</a> '
                    '<span style="color:#888">(%gp)</span></li>'
                    % (code, name, pts))
            dong.append('</ol>')

        with open('templates/practice/_phan2.html', 'w', encoding='utf-8') as f:
            f.write('\n'.join(dong) + '\n')

        self.stdout.write(self.style.SUCCESS(
            'Da sinh %d bai trong %d chu de.' % (stt, len(khoi))))
