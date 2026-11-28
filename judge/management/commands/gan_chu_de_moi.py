"""Gan 17 chu de moi (theo lo trinh cua Nguyen) vao cac bai, tu scripts/nhan_17.json.
Chay lai nhieu lan khong bi nhan doi."""
import json
import os

from django.core.management.base import BaseCommand
from django.db.models import Count

from judge.models import Problem, ProblemType

TEN = {
    'coban': 'Programming basics (Lập trình cơ bản)',
    'sohoc': 'Number theory (Số học)',
    'mang': 'Arrays (Mảng)',
    'xau': 'Strings (Xâu ký tự)',
    'sapxep': 'Sorting (Sắp xếp)',
    'chatnhiphan': 'Binary search (Tìm kiếm nhị phân)',
    'haicontro': 'Two pointers (Hai con trỏ)',
    'ctdl': 'Data structures (Cấu trúc dữ liệu)',
    'tohop': 'Combinatorics (Tổ hợp)',
    'thamlam': 'Greedy algorithms (Tham lam)',
    'quaylui': 'Backtracking (Quay lui)',
    'qhd': 'Dynamic programming (Quy hoạch động)',
    'cayphandoan': 'Range queries (Truy vấn đoạn)',
    'dothi': 'Graphs (Đồ thị)',
    'duongdi': 'Shortest paths (Đường đi ngắn nhất)',
    'cay': 'Trees (Cây)',
    'luong': 'Flows and matching (Luồng và ghép cặp)',
}


class Command(BaseCommand):
    help = 'Gan 17 chu de moi vao cac bai'

    def handle(self, *a, **o):
        data = json.load(open('/code/scripts/nhan_17.json', encoding='utf-8'))

        # Chi sao luu mot lan, de con duong quay lai
        duong_dan = '/code/scripts/types_truoc.json'
        if os.path.exists(duong_dan):
            self.stdout.write('Da co ban sao luu tu truoc, giu nguyen.')
        else:
            truoc = {p.code: list(p.types.values_list('name', flat=True))
                     for p in Problem.objects.all()}
            json.dump(truoc, open(duong_dan, 'w', encoding='utf-8'),
                      ensure_ascii=False)
            self.stdout.write('Da luu trang thai cu (%d bai).' % len(truoc))

        loai = {}
        for ma, ten in TEN.items():
            t, _ = ProblemType.objects.get_or_create(
                name=ma, defaults={'full_name': ten})
            if t.full_name != ten:
                t.full_name = ten
                t.save()
            loai[ma] = t

        gan = thieu = 0
        for code, v in data.items():
            p = Problem.objects.filter(code=code).first()
            if p is None:
                thieu += 1
                continue
            if v['topics']:
                p.types.add(*[loai[m] for m in v['topics']])
                gan += 1

        # 19 bai nhap mon
        for p in Problem.objects.filter(code__startswith='intro'):
            p.types.add(loai['coban'])

        self.stdout.write(self.style.SUCCESS(
            'Da gan chu de cho %d bai (khong thay %d bai).' % (gan, thieu)))
        for t in (ProblemType.objects.filter(name__in=TEN)
                  .annotate(n=Count('problem')).order_by('-n')):
            self.stdout.write('  %-12s %4d bai  [%s]' % (t.name, t.n, t.full_name))
