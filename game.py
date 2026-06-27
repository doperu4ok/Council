import random
from colorama import Fore, Style, init
from collections import Counter

# Ініціалізація colorama для кольорового виводу
init(autoreset=True)


# ==================== КЛАСИ МОТИВАЦІЙ ====================
class Motivation:
    MOTIVATIONS = {
        "Глобальний вплив": {
            "description": "Прагне домінувати в світовій політиці. Отримує очки за жорсткі дії та вето.",
            "bonuses": {
                "veto": 3,
                "hard_resolution": 2,
                "escalation_4": 4,
                "coalition_join": 1
            },
            "penalties": {
                "deescalation": -2,
                "soft_resolution": -1
            }
        },
        "Мультисторонність": {
            "description": "Підтримує співпрацю і консенсус. Отримує очки за спільні рішення.",
            "bonuses": {
                "joint_resolution": 3,
                "deescalation": 2,
                "un_funding": 2,
                "consensus": 1
            },
            "penalties": {
                "veto": -3,
                "hard_resolution": -1
            }
        },
        "Реаліст-ізоляціоніст": {
            "description": "Захищає суверенітет. Отримує очки за блокування втручання.",
            "bonuses": {
                "block_peacekeeping": 3,
                "abstain": 2,
                "reject_intervention": 2
            },
            "penalties": {
                "support_peacekeeping": -2,
                "coalition_join": -1
            }
        },
        "Гуманітарист": {
            "description": "Прагне допомогти світу. Отримує очки за гуманітарні дії.",
            "bonuses": {
                "humanitarian_corridor": 3,
                "deescalation": 2,
                "liberal_resolution": 2
            },
            "penalties": {
                "escalation": -1,  # Штраф за кожен рівень ескалації
                "military_action": -2
            }
        },
        "Торговий прагматик": {
            "description": "Фокусується на економічних вигодах. Отримує очки за санкції та угоди.",
            "bonuses": {
                "sanctions_against_rivals": 3,
                "energy_deals": 2,
                "lift_sanctions": 2
            },
            "penalties": {
                "escalation_5": -3,
                "military_action": -1
            }
        },
        "Баланс сил": {
            "description": "Прагне уникнути домінації однієї коаліції. Отримує очки за розрив союзу.",
            "bonuses": {
                "break_coalition": 3,
                "strange_alliance": 2,
                "temporary_veto": 1
            },
            "penalties": {
                "support_dominant_coalition": -2
            }
        },
        "Невидимий дипломат": {
            "description": "Прагне таємних угод. Отримує очки за приховані дії.",
            "bonuses": {
                "backdoor_agreement": 4,
                "one_on_one_deal": 3,
                "hidden_bonus": 2
            },
            "penalties": {
                "public_action": -1
            }
        }
    }

    def __init__(self, name):
        self.name = name
        self.description = self.MOTIVATIONS[name]["description"]
        self.bonuses = self.MOTIVATIONS[name]["bonuses"]
        self.penalties = self.MOTIVATIONS[name]["penalties"]

    def apply_bonus(self, action, region, **kwargs):
        """Застосовує бонус за дію, якщо вона відповідає мотивації."""
        if action in self.bonuses:
            region.add_score(self.bonuses[action])
        if action in self.penalties:
            region.add_score(self.penalties[action])
        
        # Спеціальні випадки (наприклад, штраф за ескалацію для Гуманітариста)
        if "escalation" in self.penalties and action == "escalation":
            region.add_score(self.penalties["escalation"] * kwargs.get("level", 0))


# ==================== КАРТИ ПОЗИЦІЙ ====================
class PositionCard:
    POSITIONS = [
        "Засудити атаку",
        "Висловити занепокоєння",
        "Запропонувати санкції",
        "Погрожувати вето",
        "Закликати до розслідування",
        "Ввести миротворців"
    ]

    def __init__(self):
        self.name = random.choice(self.POSITIONS)


# ==================== ТРЕК ЕСКАЛАЦІЇ ====================
class EscalationTrack:
    def __init__(self):
        self.level = 1  # Початковий рівень: Статус-кво
        self.max_level = 6
        self.level_names = {
            1: "Статус-кво",
            2: "Напруження",
            3: "Кризовий стан",
            4: "Санкційна війна / Часткова мобілізація",
            5: "Пряме зіткнення",
            6: "Конфлікт (Фіаско ООН)"
        }

    def change_level(self, delta):
        self.level += delta
        if self.level < 1:
            self.level = 1
        if self.level > self.max_level:
            self.level = self.max_level
        return self.level

    def __str__(self):
        return f"{Fore.RED}Рівень ескалації: {self.level} ({self.level_names[self.level]}){Style.RESET_ALL}"


# ==================== РЕГІОНИ ====================
class Region:
    REGIONS = [
        "Північна Америка",
        "Південна Америка",
        "Європа",
        "Близький Схід",
        "Африка",
        "Азія",
        "Південна Азія"
    ]

    def __init__(self, name):
        self.name = name
        self.resources = {
            "Економіка": 10,
            "Військові": 5,
            "Наука": 5,
            "Дипломатія": 5,
            "Природні ресурси": 5
        }
        self.score = 0
        self.motivations = []  # Список мотивацій (1-2 карти)
        self.current_position = None  # Поточна позиційна карта
        self.veto_count = 0  # Лічильник вето (для штрафів)
        self.last_choice = None  # Для Confirmation Bias
        self.last_lost_resources = False  # Для Loss Aversion
        self.current_bias = None  # Поточний модифікатор (bias)

    def add_motivation(self, motivation):
        self.motivations.append(motivation)

    def set_position(self, position):
        self.current_position = position

    def spend_resources(self, resource, amount):
        if self.resources[resource] >= amount:
            self.resources[resource] -= amount
            return True
        return False

    def add_resource(self, resource, amount=1):
        self.resources[resource] += amount

    def add_score(self, points):
        self.score += points

    def set_bias(self, bias):
        self.current_bias = bias

    def apply_motivations(self, action, **kwargs):
        """Застосовує бонуси/штрафи за мотиваціями для дії."""
        for motivation in self.motivations:
            motivation.apply_bonus(action, self, **kwargs)

    def __str__(self):
        bias_str = f" | {Fore.MAGENTA}Модифікатор: {self.current_bias}{Style.RESET_ALL}" if self.current_bias else ""
        position_str = f" | {Fore.CYAN}Позиція: {self.current_position.name}{Style.RESET_ALL}" if self.current_position else ""
        motivations_str = f" | {Fore.YELLOW}Мотивації: {', '.join([m.name for m in self.motivations])}{Style.RESET_ALL}" if self.motivations else ""
        return f"{Fore.GREEN}{self.name}{Style.RESET_ALL}: {self.resources} | {Fore.YELLOW}Очки: {self.score}{Style.RESET_ALL}{motivations_str}{bias_str}{position_str}"


# ==================== МОДИФІКАТОРИ (BIAS) ====================
BIASES = [
    {
        "name": "Overconfidence",
        "description": "Надмірна впевненість: не можете обрати пасивні дії.",
        "restriction": lambda options, region: [i for i, opt in enumerate(options) if "Утриматися" not in opt["name"] and "Відступити" not in opt["name"]]
    },
    {
        "name": "Loss Aversion",
        "description": "Уникнення втрат: якщо втратили ресурси минулого раунду, обираєте найагресивніший варіант.",
        "restriction": lambda options, region: [len(options) - 1] if getattr(region, 'last_lost_resources', False) else list(range(len(options)))
    },
    {
        "name": "Anchoring",
        "description": "Ефект якоря: з 70% ймовірністю обираєте перший варіант.",
        "restriction": lambda options, region: [0] if random.random() < 0.7 else list(range(len(options)))
    },
    {
        "name": "Framing Effect",
        "description": "Ефект формулювання: варіанти дій переформульовуються.",
        "restriction": lambda options, region: list(range(len(options))),
        "framing": {
            "Кооперуватись": "Ризикувати стабільністю",
            "Діяти самостійно": "Зберегти ресурси",
            "Вето": "Захисний маневр",
            "Ігнорувати": "Сподіватися на удачу",
            "Співпрацювати": "Довіритися іншим",
            "Зрадити": "Максимізувати вигоду",
            "Відступити": "Уникнути конфлікту",
            "Триматись": "Показати силу",
            "Полювати на оленя": "Інвестувати в майбутнє",
            "Полювати на кролика": "Отримати швидку вигоду"
        }
    },
    {
        "name": "Confirmation Bias",
        "description": "Підтвердження упередження: мусите обрати варіант, подібний до попереднього.",
        "restriction": lambda options, region: [i for i, opt in enumerate(options) if region.last_choice is None or opt["name"] == region.last_choice]
    }
]


# ==================== ПОДІЇ ====================
class Event:
    def __init__(self, name, description, options, region=None, base_escalation=1):
        self.name = name
        self.description = description
        self.options = options
        self.region = region  # Регіон, де відбувається подія (None = глобальна)
        self.base_escalation = base_escalation  # Початковий рівень ескалації (1-3)

    def apply_effect(self, option_index, regions, votes, escalation_track):
        option = self.options[option_index]
        
        # Перевіряємо, чи хтось наклав вето
        veto_used = any(vote == 2 for vote in votes)  # Вето — це варіант 3 (індекс 2)
        if veto_used:
            # Штраф для тих, хто наклав вето
            for i, region in enumerate(regions):
                if votes[i] == 2:
                    region.add_score(-10)
                    region.veto_count += 1
                    region.spend_resources("Дипломатія", 1)
                    # Штраф за багаторазове вето
                    if region.veto_count >= 2:
                        region.add_score(-5)  # Додатковий штраф
                    if region.veto_count >= 3:
                        region.add_score(-10)
            
            # Змінюємо рівень ескалації
            escalation_track.change_level(1)
            return {
                "threat_change": 3,
                "message": Fore.RED + "Хтось наклав вето! Рівень загрози зріс на 3. Ескалація: +1."
            }
        
        # Кооперація
        if "Кооперуватись" in option["name"] or "Співпрацювати" in option["name"]:
            for region in regions:
                for resource, amount in option["cost"].items():
                    if not region.spend_resources(resource, amount):
                        return {"threat_change": 0, "error": f"{region.name} не вистачає {resource}"}
            
            # Бонуси за мотивації
            for region in regions:
                region.add_score(5)
                region.apply_motivations("joint_resolution")
                region.apply_motivations("deescalation")
            
            # Локальний бонус для регіону події
            if self.region:
                for region in regions:
                    if region.name == self.region:
                        region.add_resource("Економіка", 1)
                        region.add_resource("Дипломатія", 1)
            
            escalation_track.change_level(-1)
            return {
                "threat_change": -2,
                "message": Fore.GREEN + "Криза вирішена завдяки кооперації! +5 очок кожному. Ескалація: -1."
            }
        
        # Самостійна дія
        elif "Діяти самостійно" in option["name"] or "Полювати на кролика" in option["name"] or "Експлуатувати" in option["name"]:
            acting_regions = [regions[i] for i, vote in enumerate(votes) if vote == option_index]
            if not acting_regions:
                return {"threat_change": 0, "error": "Ніхто не обрав цю дію."}
            
            for region in acting_regions:
                for resource, amount in option["cost"].items():
                    if not region.spend_resources(resource, amount):
                        return {"threat_change": 0, "error": f"{region.name} не вистачає {resource}"}
                region.add_score(2)
                region.apply_motivations("solo_action")
            
            for i, region in enumerate(regions):
                if votes[i] != option_index:
                    region.spend_resources("Дипломатія", 1)
            
            escalation_track.change_level(0)
            return {
                "threat_change": -1,
                "message": Fore.YELLOW + "Криза вирішена самостійно. +2 очки діячам, інші втрачають 1 Дипломатію. Ескалація: 0."
            }
        
        # Ігнорування
        elif "Ігнорувати" in option["name"]:
            for i, region in enumerate(regions):
                if votes[i] == option_index:
                    region.add_score(-5)
                    region.apply_motivations("ignore_crisis")
            
            # Локальний штраф для регіону події
            if self.region:
                for region in regions:
                    if region.name == self.region:
                        region.spend_resources("Економіка", 2)
                        region.spend_resources("Природні ресурси", 1)
            
            escalation_track.change_level(1)
            return {
                "threat_change": 5,
                "message": Fore.RED + "Криза ігнорується! Рівень загрози зріс на 5. -5 очок ігноруючим. Ескалація: +1."
            }
        
        # Вето (вже оброблено вище)
        elif "Вето" in option["name"]:
            escalation_track.change_level(1)
            return {
                "threat_change": 3,
                "message": Fore.RED + "Вето накладено! Рівень загрози зріс на 3. Ескалація: +1."
            }
        
        # Ділема в'язня: Співпрацювати або Зрадити
        elif "Співпрацювати" in option["name"]:
            cooperating_regions = [regions[i] for i, vote in enumerate(votes) if vote == option_index]
            betraying_regions = [regions[i] for i, vote in enumerate(votes) if "Зрадити" in self.options[vote]["name"]]
            
            for region in cooperating_regions:
                for resource, amount in option["cost"].items():
                    if not region.spend_resources(resource, amount):
                        return {"threat_change": 0, "error": f"{region.name} не вистачає {resource}"}
                
                if not betraying_regions:
                    region.add_score(5)
                    region.apply_motivations("joint_resolution")
                else:
                    region.spend_resources("Економіка", 3)
                    region.add_score(-2)
                    region.apply_motivations("betrayed")
            
            for region in betraying_regions:
                region.add_score(2)
                region.apply_motivations("betray")
            
            delta_escalation = -1 if not betraying_regions else 1
            escalation_track.change_level(delta_escalation)
            return {
                "threat_change": -2 if not betraying_regions else 2,
                "message": Fore.GREEN + "Всі співпрацюють!" if not betraying_regions else Fore.RED + "Хтось зрадив! Рівень загрози зріс. Ескалація: {}".format("+1" if betraying_regions else "-1")
            }
        
        elif "Зрадити" in option["name"]:
            betraying_regions = [regions[i] for i, vote in enumerate(votes) if vote == option_index]
            cooperating_regions = [regions[i] for i, vote in enumerate(votes) if "Співпрацювати" in self.options[vote]["name"]]
            
            for region in betraying_regions:
                region.add_score(2)
                region.apply_motivations("betray")
            
            for region in cooperating_regions:
                region.spend_resources("Економіка", 3)
                region.add_score(-2)
                region.apply_motivations("betrayed")
            
            escalation_track.change_level(1)
            return {
                "threat_change": 2,
                "message": Fore.RED + "Зрада! Рівень загрози зріс. Ескалація: +1."
            }
        
        # Куряча гра: Відступити або Триматись
        elif "Відступити" in option["name"]:
            retreating_regions = [regions[i] for i, vote in enumerate(votes) if vote == option_index]
            holding_regions = [regions[i] for i, vote in enumerate(votes) if "Триматись" in self.options[vote]["name"]]
            
            for region in retreating_regions:
                for resource, amount in option["cost"].items():
                    if not region.spend_resources(resource, amount):
                        return {"threat_change": 0, "error": f"{region.name} не вистачає {resource}"}
            
            if holding_regions:
                for region in retreating_regions:
                    region.spend_resources("Військові", 1)
                    region.apply_motivations("retreat")
                for region in holding_regions:
                    region.add_score(2)
                    region.apply_motivations("hold")
                escalation_track.change_level(1)
                return {
                    "threat_change": 1,
                    "message": Fore.YELLOW + "Хтось тримається! Рівень загрози зріс на 1. Ескалація: +1."
                }
            else:
                for region in retreating_regions:
                    region.add_score(3)
                    region.apply_motivations("retreat")
                escalation_track.change_level(-1)
                return {
                    "threat_change": -2,
                    "message": Fore.GREEN + "Всі відступили! Рівень загрози зменшився на 2. Ескалація: -1."
                }
        
        elif "Триматись" in option["name"]:
            holding_regions = [regions[i] for i, vote in enumerate(votes) if vote == option_index]
            retreating_regions = [regions[i] for i, vote in enumerate(votes) if "Відступити" in self.options[vote]["name"]]
            
            if retreating_regions:
                for region in holding_regions:
                    region.add_score(2)
                    region.apply_motivations("hold")
                escalation_track.change_level(1)
                return {
                    "threat_change": 1,
                    "message": Fore.YELLOW + "Хтось відступив! Рівень загрози зріс на 1. Ескалація: +1."
                }
            else:
                for region in holding_regions:
                    region.spend_resources("Військові", 2)
                    region.apply_motivations("hold")
                escalation_track.change_level(2)
                return {
                    "threat_change": 5,
                    "message": Fore.RED + "Всі тримаються! Війна неминуча! Рівень загрози зріс на 5. Ескалація: +2."
                }
        
        else:
            return {"threat_change": 0, "message": "Невідомий варіант."}


# ==================== ГРА ====================
class Game:
    def __init__(self):
        self.regions = [Region(name) for name in Region.REGIONS]
        self.escalation_track = EscalationTrack()
        self.threat_level = 0
        self.round = 0
        self.max_rounds = 10
        
        # Призначаємо мотивації регіонам (2 карти кожному)
        for region in self.regions:
            for _ in range(2):
                motivation_name = random.choice(list(Motivation.MOTIVATIONS.keys()))
                region.add_motivation(Motivation(motivation_name))
        
        # База подій (10 подій на основі теорії ігор)
        self.events = [
            Event(
                "Ділема в'язня",
                "Два регіони підозрюються в порушенні міжнародного договору. Співпрацюйте або зрадьте.",
                [
                    {"name": "Співпрацювати", "cost": {"Дипломатія": 2}},
                    {"name": "Зрадити", "cost": {}},
                    {"name": "Вето", "cost": {}}
                ],
                base_escalation=2
            ),
            Event(
                "Куряча гра",
                "Два регіони на межі війни. Відступіть або тримайтесь.",
                [
                    {"name": "Відступити", "cost": {"Військові": 3}},
                    {"name": "Триматись", "cost": {}},
                    {"name": "Вето", "cost": {}}
                ],
                base_escalation=2
            ),
            Event(
                "Оленячий полювання",
                "Регіони можуть полювати на оленя (кооперація) або на кролика (індивідуально).",
                [
                    {"name": "Полювати на оленя", "cost": {"Економіка": 2, "Наука": 2}},
                    {"name": "Полювати на кролика", "cost": {"Економіка": 1}},
                    {"name": "Вето", "cost": {}}
                ],
                base_escalation=1
            ),
            Event(
                "Громадське благо",
                "Регіони можуть інвестувати в боротьбу з пандемією або залишити гроші собі.",
                [
                    {"name": "Інвестувати", "cost": {"Економіка": 3}},
                    {"name": "Залишити собі", "cost": {}},
                    {"name": "Вето", "cost": {}}
                ],
                base_escalation=1
            ),
            Event(
                "Трагедія спільних ресурсів",
                "Регіони експлуатують спільний ресурс (рибу в океані).",
                [
                    {"name": "Обмежити вилов", "cost": {"Природні ресурси": 2}},
                    {"name": "Експлуатувати", "cost": {}},
                    {"name": "Вето", "cost": {}}
                ],
                base_escalation=1
            ),
            Event(
                "Піратство",
                "Пірати атакують торговельні шляхи в Індії.",
                [
                    {"name": "Кооперуватись", "cost": {"Військові": 2, "Економіка": 1}},
                    {"name": "Діяти самостійно", "cost": {"Військові": 4}},
                    {"name": "Вето", "cost": {}},
                    {"name": "Ігнорувати", "cost": {}}
                ],
                region="Південна Азія",
                base_escalation=2
            ),
            Event(
                "Міграційна криза",
                "Масовий приплив мігрантів до Європи.",
                [
                    {"name": "Кооперуватись", "cost": {"Економіка": 2, "Природні ресурси": 2}},
                    {"name": "Діяти самостійно", "cost": {"Економіка": 5}},
                    {"name": "Вето", "cost": {}},
                    {"name": "Ігнорувати", "cost": {}}
                ],
                region="Європа",
                base_escalation=3
            ),
            Event(
                "Кібератака",
                "Хакери атакують критичну інфраструктуру в США.",
                [
                    {"name": "Кооперуватись", "cost": {"Наука": 3, "Економіка": 2}},
                    {"name": "Діяти самостійно", "cost": {"Наука": 6}},
                    {"name": "Вето", "cost": {}},
                    {"name": "Ігнорувати", "cost": {}}
                ],
                region="Північна Америка",
                base_escalation=2
            ),
            Event(
                "Енергетична криза",
                "Нестача нафти та газу на Близькому Сході.",
                [
                    {"name": "Кооперуватись", "cost": {"Економіка": 3, "Природні ресурси": 2}},
                    {"name": "Діяти самостійно", "cost": {"Економіка": 7}},
                    {"name": "Вето", "cost": {}},
                    {"name": "Ігнорувати", "cost": {}}
                ],
                region="Близький Схід",
                base_escalation=3
            ),
            Event(
                "Кліматична катастрофа",
                "Глобальне потепління викликає стихійні лиха в Африці.",
                [
                    {"name": "Кооперуватись", "cost": {"Наука": 4, "Економіка": 3}},
                    {"name": "Діяти самостійно", "cost": {"Наука": 8}},
                    {"name": "Вето", "cost": {}},
                    {"name": "Ігнорувати", "cost": {}}
                ],
                region="Африка",
                base_escalation=1
            )
        ]

    def assign_biases(self):
        """Призначити випадкові модифікатори кожному регіону на раунд."""
        for region in self.regions:
            bias = random.choice(BIASES)
            region.set_bias(bias["name"])
            region.last_lost_resources = False

    def assign_positions(self):
        """Призначити випадкові позиційні карти кожному регіону на кризу."""
        for region in self.regions:
            region.set_position(PositionCard())

    def update_motivations(self):
        """Оновити мотивації регіонів (після кожних 3 криз)."""
        if self.round % 3 == 0 and self.round > 0:
            for region in self.regions:
                if random.random() < 0.5:  # 50% шанс змінити одну мотивацію
                    idx = random.randint(0, 1)
                    motivation_name = random.choice(list(Motivation.MOTIVATIONS.keys()))
                    region.motivations[idx] = Motivation(motivation_name)

    def handle_event(self, event):
        # Встановлюємо початковий рівень ескалації для події
        self.escalation_track.level = event.base_escalation
        print(Fore.CYAN + f"\n=== Подія: {event.name} ===")
        print(Fore.WHITE + event.description)
        if event.region:
            print(Fore.YELLOW + f"Локація: {event.region}{Style.RESET_ALL}")
        print(self.escalation_track)
        
        # Перевіряємо, чи є Framing Effect у будь-кого
        framing_active = any(region.current_bias == "Framing Effect" for region in self.regions)
        
        # Виводимо варіанти дій (з урахуванням Framing Effect)
        for i, option in enumerate(event.options):
            option_name = option["name"]
            if framing_active:
                for bias in BIASES:
                    if bias["name"] == "Framing Effect" and option_name in bias["framing"]:
                        option_name = bias["framing"][option_name]
            cost_str = ", ".join([f"{k}: {v}" for k, v in option["cost"].items()])
            print(Fore.YELLOW + f"{i+1}. {option_name}" + (f" (Вартість: {cost_str})" if cost_str else ""))
        
        # Регіони голосують
        votes = []
        for region in self.regions:
            print(f"\n{Fore.BLUE}{region.name}{Style.RESET_ALL}:")
            print(f"  {Fore.MAGENTA}Модифікатор: {region.current_bias}{Style.RESET_ALL}")
            print(f"  {Fore.CYAN}Позиція: {region.current_position.name}{Style.RESET_ALL}")
            print(f"  {Fore.YELLOW}Мотивації: {', '.join([m.name for m in region.motivations])}{Style.RESET_ALL}")
            
            if region.current_bias == "Confirmation Bias":
                print(f"  {Fore.CYAN}Ви мусите обрати варіант, подібний до попереднього: {region.last_choice}{Style.RESET_ALL}")
            
            # Визначення доступних варіантів залежно від модифікатора
            available_options = list(range(len(event.options)))
            for bias in BIASES:
                if region.current_bias == bias["name"]:
                    available_options = bias["restriction"](event.options, region)
                    break
            
            print(f"  Доступні варіанти: {', '.join([str(i+1) for i in available_options])}")
            
            while True:
                try:
                    vote = int(input(f"{Fore.BLUE}{region.name}{Style.RESET_ALL}, оберіть дію: ")) - 1
                    if vote in available_options:
                        votes.append(vote)
                        region.last_choice = event.options[vote]["name"]
                        break
                    else:
                        print(Fore.RED + f"Невірний вибір. Доступні варіанти: {', '.join([str(i+1) for i in available_options])}")
                except ValueError:
                    print(Fore.RED + "Будь ласка, введіть число.")
        
        # Застосовуємо ефект події
        result = event.apply_effect(votes[0], self.regions, votes, self.escalation_track)
        
        # Перевіряємо, чи хтось втратив ресурси в цьому раунді (для Loss Aversion)
        for region in self.regions:
            if "threat_change" in result and result["threat_change"] > 0:
                region.last_lost_resources = True
        
        if "threat_change" in result:
            self.threat_level += result["threat_change"]
            if self.threat_level < 0:
                self.threat_level = 0
        
        if "message" in result:
            print(result["message"])
        if "error" in result:
            print(Fore.RED + result["error"])
            if "threat_change" in result:
                self.threat_level -= result["threat_change"]
        
        print(Fore.MAGENTA + f"Рівень загрози: {self.threat_level}")

    def play_round(self):
        self.round += 1
        print(Fore.CYAN + f"\n{'='*50}")
        print(Fore.CYAN + f"=== Раунд {self.round} з {self.max_rounds} ===")
        print(Fore.CYAN + f"{'='*50}")
        
        # Оновлюємо мотивації (після кожних 3 раундів)
        self.update_motivations()
        
        # Призначаємо модифікатори та позиції
        self.assign_biases()
        self.assign_positions()
        
        # Виводимо стан регіонів
        for region in self.regions:
            print(region)
        
        # Вибираємо випадкову подію
        event = random.choice(self.events)
        self.handle_event(event)
        
        # Перевірка умови програшу (ескалація до 6 рівня)
        if self.escalation_track.level >= 6:
            print(Fore.RED + "\n💥 Глобальна катастрофа! Світова війна почалася. Всі програли!")
            self._print_final_scores()
            return False
        
        # Перевірка умови програшу (рівень загрози)
        if self.threat_level >= 20:
            print(Fore.RED + "\n💥 Глобальна катастрофа! Рівень загрози досяг максимуму. Всі програли!")
            self._print_final_scores()
            return False
        
        # Перевірка умови перемоги
        if self.round >= self.max_rounds:
            print(Fore.GREEN + "\n🎉 Всім вдалося уникнути глобальної катастрофи! Перемога!")
            self._print_final_scores()
            return False
        
        # Кожен регіон отримує 1 ресурс на вибір
        for region in self.regions:
            print(f"\n{Fore.BLUE}{region.name}{Style.RESET_ALL}, оберіть ресурс для отримання:")
            for i, resource in enumerate(region.resources.keys()):
                print(f"{i+1}. {resource}")
            while True:
                try:
                    choice = int(input(f"Ваш вибір (1-{len(region.resources)}): ")) - 1
                    if 0 <= choice < len(region.resources):
                        resource = list(region.resources.keys())[choice]
                        region.add_resource(resource, 1)
                        break
                    else:
                        print(Fore.RED + "Невірний вибір.")
                except ValueError:
                    print(Fore.RED + "Будь ласка, введіть число.")
        
        return True

    def _print_final_scores(self):
        # Додаємо очки за залишки ресурсів
        for region in self.regions:
            region.add_score(sum(region.resources.values()))
        
        # Додаємо очки за мотивації (фінальна перевірка)
        for region in self.regions:
            for motivation in region.motivations:
                if self.escalation_track.level <= 2:
                    motivation.apply_bonus("deescalation", region, level=self.escalation_track.level)
                if region.veto_count >= 1:
                    motivation.apply_bonus("veto", region)
        
        print("\n" + Fore.CYAN + "="*50)
        print(Fore.CYAN + "=== ФІНАЛЬНІ РЕЗУЛЬТАТИ ===")
        print(Fore.CYAN + "="*50)
        print(f"{self.escalation_track}")
        print(Fore.WHITE + "Рівень загрози: " + Fore.RED + f"{self.threat_level}" + Style.RESET_ALL)
        
        # Визначення типу перемоги
        print("\n--- Типи перемог ---")
        
        # Strategic Victory (виконання прихованих цілей)
        strategic_winners = []
        for region in self.regions:
            if region.score >= 30:
                strategic_winners.append(region)
        if strategic_winners:
            print(Fore.YELLOW + "🏆 Strategic Victory (виконання прихованих цілей): " + Style.RESET_ALL + ", ".join([r.name for r in strategic_winners]))
        
        # Diplomatic Victory (найбільший вплив)
        diplomatic_winner = max(self.regions, key=lambda r: r.score)
        print(Fore.YELLOW + "🏆 Diplomatic Victory (найбільший вплив): " + Style.RESET_ALL + diplomatic_winner.name)
        
        # Humanitarian Victory (найнижчий рівень ескалації)
        if self.escalation_track.level <= 2:
            humanitarian_winners = [r for r in self.regions if r.score >= 20]
            if humanitarian_winners:
                print(Fore.YELLOW + "🏆 Humanitarian Victory (світ стабільний): " + Style.RESET_ALL + ", ".join([r.name for r in humanitarian_winners]))
        
        # Chaos Victory (найбільший хаос)
        if self.escalation_track.level >= 5:
            chaos_winners = [r for r in self.regions if r.veto_count >= 2]
            if chaos_winners:
                print(Fore.YELLOW + "🏆 Chaos Victory (підрив системи): " + Style.RESET_ALL + ", ".join([r.name for r in chaos_winners]))
        
        print("\n--- Рейтинг регіонів ---")
        for region in sorted(self.regions, key=lambda x: x.score, reverse=True):
            print(f"{Fore.GREEN}{region.name}{Style.RESET_ALL}: {Fore.YELLOW}{region.score} очок{Style.RESET_ALL}")

    def display_intro(self):
        """
        Відображає детальний вступ з правилами гри
        """
        intro_text = Fore.CYAN + "="*70 + "\n"
        intro_text += Fore.YELLOW + "=== ВІТАЄМО ВАС У РАДІ БЕЗПЕКИ ООН ===" + "\n\n"
        intro_text += Fore.WHITE + "Світ, який ви знаєте, більше не існує.\n\n"
        intro_text += Fore.WHITE + "Після десятиліть глобалізації та економічної інтеграції світ " + Fore.YELLOW + "**розділився на конкуруючі економічні кластери**" + Fore.WHITE + ", де кордони пройшли не за національністю, а за " + Fore.YELLOW + "**економічною силою та торговельними інтересами**" + Fore.WHITE + ".\n"
        intro_text += Fore.WHITE + "Політична інтеграція поступилася місцем " + Fore.YELLOW + "**економічній співпраці**" + Fore.WHITE + ", а там, де немає спільних інтересів — немає і союзу.\n\n"
        
        intro_text += Fore.WHITE + "Сьогодні ви представляєте " + Fore.GREEN + "**один з ключових регіонів світу**" + Fore.WHITE + " — Північну Америку, Європу, Азію, Африку, Близький Схід чи Південну Азію.\n"
        intro_text += Fore.WHITE + "Ваше завдання — " + Fore.GREEN + "**навігати в світі, де кожна криза може або зміцнити ваш вплив, або призвести до глобального конфлікту**" + Fore.WHITE + ".\n\n"
        
        intro_text += Fore.YELLOW + "Кожен раунд випадає нова криза:\n" + Fore.WHITE + "\n"
        intro_text += "🔹 Піратство, яке загрожує торговельним шляхам.\n"
        intro_text += "🔹 Кібератаки, які паралізують економіку.\n"
        intro_text += "🔹 Міграційні хвилі, що дестабілізують регіони.\n"
        intro_text += "🔹 Енергетичні кризи, які ставлять під загрозу промисловість.\n"
        intro_text += "🔹 Кліматичні катастрофи, що руйнують інфраструктуру.\n\n"
        
        intro_text += Fore.YELLOW + "**Ваші рішення визначать майбутнє світу:**\n" + Fore.WHITE + "\n"
        intro_text += "✅ **Кооперуватись** — і ви зможете подолати кризи разом, але ризикуєте втратити частину суверенітету.\n"
        intro_text += "✅ **Діяти самостійно** — і ви збережете ресурси, але можете спровокувати ескалацію.\n"
        intro_text += "✅ **Накласти вето** — і ви захистите свої інтереси, але підвищите рівень загрози для всіх.\n"
        intro_text += "✅ **Ігнорувати кризу** — і ви заощадите сили, але світ стане небезпечнішим.\n\n"
        
        intro_text += Fore.YELLOW + "**Пам'ятайте:**\n" + Fore.WHITE + "\n"
        intro_text += "🔹 Кожен регіон має " + Fore.MAGENTA + "**приховані мотивації**" + Fore.WHITE + " — ніхто не знає, чому інші голосують так чи інакше.\n"
        intro_text += "🔹 " + Fore.RED + "**Ескалація загрози**" + Fore.WHITE + " зростає з кожним непродуманим рішенням.\n"
        intro_text += "🔹 " + Fore.GREEN + "**Ваші дії формують історію**" + Fore.WHITE + " — чи стане світ стабільнішим, чи впаде у хаос?\n\n"
        
        intro_text += Fore.CYAN + "="*70 + "\n"
        intro_text += Fore.GREEN + "=== ВИ ПОЧИНАЄТЕ ГРУ ===" + "\n"
        intro_text += Fore.WHITE + "Світ чекає на ваші рішення. " + Fore.YELLOW + "**Удачі, дипломате.**" + Style.RESET_ALL + "\n"
        intro_text += Fore.CYAN + "="*70 + "\n\n"
        
        print(intro_text)
        
        # Додатково чекаємо натискання Enter
        input(Fore.YELLOW + "Натисніть Enter, щоб продовжити..." + Style.RESET_ALL)
        print("\n")

    def start(self):
        self.display_intro()
        print(Fore.CYAN + "="*50)
        print(Fore.CYAN + "=== Гра: Рада Безпеки ООН: Кризовий Протокол ===")
        print(Fore.CYAN + "Регіони світу повинні співпрацювати, щоб уникнути глобальної катастрофи.")
        print(Fore.CYAN + "Кожен регіон має приховані мотивації та випадкові модифікатори рішень.")
        print(Fore.CYAN + "="*50)
        
        while self.play_round():
            pass


# ==================== ЗАПУСК ГРИ ====================
if __name__ == "__main__":
    game = Game()
    game.start()
