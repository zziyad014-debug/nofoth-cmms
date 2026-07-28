"""
يزرع بيانات تجريبية واقعية تعكس البنية التنظيمية الفعلية لشركة نفوذ للمنتجات الغذائية:
7 مناطق تحتوي على 53 فرعًا إجمالًا + مراكز التكلفة (3 مصانع بالرياض، مصنع جدة، معمل القصيم، سكن عمال)
+ حساب مسؤول + حسابات مقدّمي طلبات تجريبية + 4 فنيين داخليين + مقاولون + قطع غيار + عهدة مفتوحة
+ بضع معدات وتذاكر وخطط صيانة وقائية للتجربة الفورية.

الاستخدام:
    python manage.py seed_data
"""
import datetime
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from assets.models import Equipment
from custody.models import CustodyPeriod
from inventory.models import SparePart
from locations.models import Region, Site
from maintenance.models import PMSchedule
from tickets.models import Ticket
from workforce.models import Contractor, Specialty, Technician

User = get_user_model()

# اسم المنطقة -> عدد الفروع (إجمالي 53 فرعًا كما هو موزّع فعليًا على مستوى المملكة)
REGION_BRANCHES = {
    "الرياض": 15,
    "المنطقة الغربية": 12,
    "القصيم": 5,
    "المنطقة الشرقية": 8,
    "منطقة عسير": 7,
    "المنطقة الشمالية": 3,
    "المنطقة الجنوبية": 3,
}

REGION_CODE = {
    "الرياض": "RY",
    "المنطقة الغربية": "WR",
    "القصيم": "QS",
    "المنطقة الشرقية": "ER",
    "منطقة عسير": "AS",
    "المنطقة الشمالية": "NR",
    "المنطقة الجنوبية": "SR",
}


class Command(BaseCommand):
    help = "يزرع بيانات تجريبية واقعية للشركة (مناطق، فروع، مصانع، مستخدمون، فنيون، مقاولون، مخزون، عهدة...)."

    def handle(self, *args, **options):
        regions = self._seed_regions()
        sites = self._seed_sites(regions)
        self._seed_admin_and_requesters(sites)
        technicians = self._seed_technicians(sites)
        self._seed_contractors(regions)
        self._seed_spare_parts()
        self._seed_custody()
        equipment = self._seed_equipment(sites)
        self._seed_pm_schedules(sites, equipment)
        self._seed_sample_tickets(sites, equipment, technicians)

        self.stdout.write(self.style.SUCCESS("اكتملت عملية زرع البيانات التجريبية بنجاح."))
        self.stdout.write(self.style.WARNING(
            "بيانات الدخول التجريبية:\n"
            "  المسؤول:        admin / ChangeMe123!\n"
            "  مقدّم طلب (فرع): riyadh_branch1 / Requester123!\n"
            "  مقدّم طلب (مصنع): riyadh_factory1 / Requester123!\n"
            "يرجى تغيير كلمات المرور فور أول دخول للنظام."
        ))

    # ------------------------------------------------------------------
    def _seed_regions(self):
        regions = {}
        for name in REGION_BRANCHES:
            region, _ = Region.objects.get_or_create(name=name)
            regions[name] = region
        return regions

    def _seed_sites(self, regions):
        sites = {"branches": [], "riyadh_factories": [], "jeddah_factory": None,
                  "qassim_workshop": None, "housing": None}

        for region_name, count in REGION_BRANCHES.items():
            region = regions[region_name]
            code_prefix = REGION_CODE[region_name]
            for i in range(1, count + 1):
                code = f"BR-{code_prefix}-{i:02d}"
                site, _ = Site.objects.get_or_create(
                    code=code,
                    defaults=dict(
                        name=f"فرع {region_name} {i}", region=region, kind=Site.Kind.BRANCH,
                    ),
                )
                sites["branches"].append(site)

        riyadh_region = regions["الرياض"]
        western_region = regions["المنطقة الغربية"]
        qassim_region = regions["القصيم"]

        for i in range(1, 4):
            factory, _ = Site.objects.get_or_create(
                code=f"FCT-RY-{i}",
                defaults=dict(name=f"مصنع الرياض {i}", region=riyadh_region, kind=Site.Kind.FACTORY),
            )
            sites["riyadh_factories"].append(factory)

        sites["jeddah_factory"], _ = Site.objects.get_or_create(
            code="FCT-JD-1", defaults=dict(name="مصنع جدة", region=western_region, kind=Site.Kind.FACTORY),
        )
        sites["qassim_workshop"], _ = Site.objects.get_or_create(
            code="WS-QS-1", defaults=dict(name="معمل القصيم", region=qassim_region, kind=Site.Kind.WORKSHOP),
        )
        sites["housing"], _ = Site.objects.get_or_create(
            code="HS-RY-1", defaults=dict(name="سكن عمال الرياض", region=riyadh_region, kind=Site.Kind.HOUSING),
        )
        return sites

    def _seed_admin_and_requesters(self, sites):
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin", email="admin@nufooth.local", password="ChangeMe123!",
                first_name="مسؤول", last_name="النظام", role=User.Role.ADMIN,
            )

        requester_defs = [
            ("riyadh_branch1", sites["branches"][0]),
            ("jeddah_factory1", sites["jeddah_factory"]),
            ("riyadh_factory1", sites["riyadh_factories"][0]),
            ("qassim_workshop1", sites["qassim_workshop"]),
        ]
        for username, site in requester_defs:
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username, password="Requester123!", role=User.Role.REQUESTER,
                    site=site, first_name="مقدّم طلب", last_name=str(site),
                )

    def _seed_technicians(self, sites):
        defs = [
            ("أحمد الرياض", Specialty.ELECTRICAL, sites["riyadh_factories"][0]),
            ("سعيد الرياض", Specialty.HVAC, sites["riyadh_factories"][1]),
            ("خالد الرياض", Specialty.PLUMBING, sites["riyadh_factories"][2]),
            ("فهد جدة", Specialty.ELECTRICAL, sites["jeddah_factory"]),
        ]
        technicians = []
        for name, specialty, base_site in defs:
            tech, _ = Technician.objects.get_or_create(
                name=name, defaults=dict(specialty=specialty, base_site=base_site, phone="05xxxxxxxx"),
            )
            technicians.append(tech)
        return technicians

    def _seed_contractors(self, regions):
        defs = [
            ("مؤسسة الخليج للتكييف", Specialty.HVAC, regions["المنطقة الشرقية"]),
            ("شركة الكهرباء المتقدمة", Specialty.ELECTRICAL, regions["المنطقة الغربية"]),
            ("مؤسسة سباكة الجزيرة", Specialty.PLUMBING, regions["منطقة عسير"]),
            ("شركة المصاعد الوطنية", Specialty.ELEVATORS, regions["الرياض"]),
            ("مؤسسة المولدات الحديثة", Specialty.GENERATORS, regions["القصيم"]),
            ("شركة السلامة والحريق", Specialty.FIRE_SAFETY, regions["المنطقة الشمالية"]),
        ]
        for company, specialty, region in defs:
            Contractor.objects.get_or_create(
                company_name=company,
                defaults=dict(
                    specialty=specialty, region=region, contact_person="مسؤول التواصل",
                    phone="05xxxxxxxx", pricing_notes="حسب الاتفاقية السنوية الموقعة",
                ),
            )

    def _seed_spare_parts(self):
        defs = [
            ("فلتر تكييف", "PRT-001", "قطعة", 40, 10, 45),
            ("سير مكيف", "PRT-002", "قطعة", 15, 5, 60),
            ("قاطع كهرباء 32 أمبير", "PRT-003", "قطعة", 20, 8, 35),
            ("لمبة LED صناعية", "PRT-004", "قطعة", 100, 20, 25),
            ("أنبوب PVC 2 بوصة", "PRT-005", "متر", 50, 15, 18),
            ("كمبروسر مكيف 1.5 طن", "PRT-006", "قطعة", 3, 2, 1200),
        ]
        for name, code, unit, qty, reorder, cost in defs:
            SparePart.objects.get_or_create(
                code=code, defaults=dict(
                    name=name, unit=unit, quantity_on_hand=qty, reorder_level=reorder, unit_cost=cost,
                ),
            )

    def _seed_custody(self):
        CustodyPeriod.objects.get_or_create(
            name=f"عهدة {timezone.now().strftime('%Y-%m')}",
            defaults=dict(amount=Decimal("10000"), start_date=timezone.now().date()),
        )

    def _seed_equipment(self, sites):
        demo_sites = [sites["riyadh_factories"][0], sites["jeddah_factory"], sites["branches"][0]]
        equipment = []
        categories = [Specialty.HVAC, Specialty.ELECTRICAL, Specialty.GENERATORS]
        for idx, site in enumerate(demo_sites):
            for j, category in enumerate(categories):
                tag = f"AST-{site.code}-{j+1}"
                eq, _ = Equipment.objects.get_or_create(
                    asset_tag=tag,
                    defaults=dict(
                        name=f"{dict(Specialty.choices)[category]} - {site.name}",
                        site=site, category=category,
                        install_date=datetime.date(2022, 1, 1),
                    ),
                )
                equipment.append(eq)
        return equipment

    def _seed_pm_schedules(self, sites, equipment):
        if not equipment:
            return
        PMSchedule.objects.get_or_create(
            title="تنظيف فلاتر التكييف الدوري",
            site=equipment[0].site,
            defaults=dict(
                equipment=equipment[0], category=Specialty.HVAC, frequency_days=30,
                description="تنظيف واستبدال فلاتر وحدات التكييف", next_due_date=timezone.now().date() + datetime.timedelta(days=3),
            ),
        )
        PMSchedule.objects.get_or_create(
            title="فحص دوري للمولد الاحتياطي",
            site=equipment[-1].site,
            defaults=dict(
                equipment=equipment[-1], category=Specialty.GENERATORS, frequency_days=90,
                description="فحص زيت وبطارية وتشغيل تجريبي للمولد", next_due_date=timezone.now().date() - datetime.timedelta(days=2),
            ),
        )

    def _seed_sample_tickets(self, sites, equipment, technicians):
        if Ticket.objects.exists():
            return
        requester = User.objects.filter(username="riyadh_branch1").first()
        Ticket.objects.create(
            site=sites["branches"][0], requester=requester, requester_name="مقدّم طلب تجريبي",
            fault_type=Specialty.HVAC, description="المكيف بصالة الفرع لا يبرد بشكل جيد منذ يومين.",
            priority=Ticket.Priority.URGENT,
        )
        t2 = Ticket.objects.create(
            site=sites["riyadh_factories"][0], requester=None, requester_name="مشرف الإنتاج",
            fault_type=Specialty.ELECTRICAL, description="انقطاع متكرر في التيار الكهربائي بخط الإنتاج رقم 2.",
            priority=Ticket.Priority.EMERGENCY, equipment=equipment[1] if len(equipment) > 1 else None,
        )
        if technicians:
            t2.assigned_technician = technicians[0]
            t2.assigned_at = timezone.now()
            t2.status = Ticket.Status.IN_PROGRESS
            t2.save()
