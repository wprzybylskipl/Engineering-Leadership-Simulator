from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from typing import Iterator

SUPPORTED_LOCALES = ("en", "pl")
DEFAULT_LOCALE = "en"
LOCALE_COOKIE_NAME = "els-lang"

_current_locale: ContextVar[str] = ContextVar("els_locale", default=DEFAULT_LOCALE)


UI_TRANSLATIONS: dict[str, dict[str, str]] = {
    "pl": {
        "Engineering Leadership Simulator": "Symulator Przywództwa Inżynierskiego",
        "A leadership simulation about shipping, stability, team health, and business pressure.": "Symulacja przywództwa o dowożeniu, stabilności, kondycji zespołu i presji biznesowej.",
        "Language": "Język",
        "Main navigation": "Główna nawigacja",
        "Turn-based leadership simulation under pressure": "Symulacja przywództwa pod presją prowadzona turami",
        "Lead the system, not just the sprint": "Prowadź system, nie tylko sprint",
        "Make the hard trade-offs that shape engineering teams.": "Podejmuj trudne kompromisy, które kształtują zespoły inżynierskie.",
        "Every turn tests how you balance delivery, reliability, technical debt, team morale, and stakeholder pressure. The simulation starts with a dated scenario and a fixed campaign length so the player can return at their own pace.": "Każda tura sprawdza, jak równoważysz dostarczanie, niezawodność, dług techniczny, morale zespołu i presję interesariuszy. Symulacja startuje z osadzonym w czasie scenariuszem i stałą długością kampanii, więc gracz może wracać we własnym tempie.",
        "Measure": "Oceń",
        "Leadership skill": "Umiejętności przywódcze",
        "Prioritization, judgment, delegation, and incident response.": "Priorytetyzacja, ocena, delegowanie i reagowanie na incydenty.",
        "Simulate": "Symuluj",
        "Organizational pressure": "Presja organizacyjna",
        "Requests, outages, morale shifts, and compound consequences.": "Zgłoszenia, awarie, zmiany morale i efekt kuli śnieżnej.",
        "Learn": "Ucz się",
        "Real trade-offs": "Prawdziwe kompromisy",
        "Short-term wins can create long-term failures or resilience.": "Krótko-terminowe zwycięstwa mogą budować albo niszczyć odporność na dłuższą metę.",
        "Start playing": "Zacznij grę",
        "Create account": "Załóż konto",
        "Available scenarios": "Dostępne scenariusze",
        "Live inflow": "Bieżący napływ",
        "request / event / decision": "zgłoszenie / zdarzenie / decyzja",
        "Business request": "Zgłoszenie biznesowe",
        "System event": "Zdarzenie systemowe",
        "Decision:": "Decyzja:",
        "Force shaping this turn": "Siła kształtująca tę turę",
        "Forces this turn": "Siły w tej turze",
        "Manager focus": "Obszar zarządzania",
        "incident handling": "obsługa incydentu",
        "operational resilience": "odporność operacyjna",
        "technical mitigation": "mitigacja techniczna",
        "customer communication": "komunikacja z klientami",
        "post-incident process discipline": "dyscyplina procesu po incydencie",
        "root-cause owner": "właściciel analizy przyczyny źródłowej",
        "communication": "komunikacja",
        "Simulation settings": "Ustawienia symulacji",
        "New simulation": "Nowa symulacja",
        "Home": "Strona główna",
        "Scenario": "Scenariusz",
        "Choose the company context for this run.": "Wybierz kontekst firmy dla tej rozgrywki.",
        "Turns": "Tury",
        "Default campaign length is {turns} turns, capped at 30 turns max.": "Domyślna długość kampanii to {turns} tur, maksymalnie 30.",
        "Difficulty": "Poziom trudności",
        "Pick the challenge level for this run.": "Wybierz poziom wyzwania dla tej rozgrywki.",
        "Leadership state": "Stan przywództwa",
        "Preset values are on a 0 to 100 scale and can be adjusted.": "Wartości domyślne są w skali 0-100 i można je zmieniać.",
        "Prioritization": "Priorytetyzacja",
        "Technical judgment": "Osąd techniczny",
        "Communication": "Komunikacja",
        "Team care": "Troska o zespół",
        "Forces acting on the team": "Siły działające na zespół",
        "In the simulation, you will manage the following stakeholders and external factors.": "W tej symulacji będziesz zarządzać poniższymi interesariuszami i czynnikami zewnętrznymi.",
        "On the next day you may expect": "Następnego dnia możesz się spodziewać",
        "Save simulation settings": "Zapisz ustawienia symulacji",
        "Start simulation": "Rozpocznij symulację",
        "Go over the options and adjust the simulation to your needs.": "Przejrzyj opcje i dostosuj ustawienia symulacji do swoich potrzeb.",
        "The management board has set up the following goals for you to achieve.": "Zarząd wyznaczył następujące cele do osiągnięcia.",
        "Pick the challenge level for this run.": "Wybierz poziom wyzwania dla tej rozgrywki.",
        "Easy": "Łatwy",
        "Moderate": "Średni",
        "Challenge me": "Rzuć mi wyzwanie",
        "Simulation progress": "Postęp symulacji",
        "Key simulation data": "Kluczowe dane symulacji",
        "Strategic goals": "Cele strategiczne",
        "Target, current achievement, and turn-by-turn change": "Cel, bieżący postęp i zmiana z tury na turę",
        "Current turn": "Aktualna tura",
        "Scenario and decisions": "Scenariusz i decyzje",
        "Decision needed": "Potrzebna decyzja",
        "Each move consumes leadership attention and coordination. End the turn to resolve commitments, backlog pressure, and income outcomes.": "Każdy ruch zużywa uwagę przywódczą i koordynację. Zakończ turę, aby rozliczyć zobowiązania, presję backlogu i wyniki finansowe.",
        "End turn": "Zakończ turę",
        "Turn archive": "Archiwum tur",
        "Confirm turn decision": "Potwierdź decyzję tury",
        "Apply this decision?": "Zastosować tę decyzję?",
        "Review options": "Sprawdź opcje",
        "Confirm decision": "Potwierdź decyzję",
        "Facts and metrics": "Fakty i metryki",
        "Operational performance, business execution, and system health": "Wydajność operacyjna, realizacja biznesowa i kondycja systemu",
        "Operational health": "Stan operacyjny",
        "Capacity and income snapshot": "Migawka pojemności i przychodu",
        "Business execution": "Realizacja biznesowa",
        "Results so far": "Wyniki do tej pory",
        "Trend over turns for stability, trust, morale, and technical debt. Higher is better except technical debt.": "Trend w kolejnych turach dla stabilności, zaufania, morale i długu technicznego. Wyżej znaczy lepiej, poza długiem technicznym.",
        "Stability": "Stabilność",
        "Trust": "Zaufanie",
        "Morale": "Morale",
        "Technical debt": "Dług techniczny",
        "Simulation completed": "Symulacja zakończona",
        "The {turns}-turn campaign has ended. Use the results summary to review your leadership pattern.": "Kampania licząca {turns} tur dobiegła końca. Użyj podsumowania wyników, aby przejrzeć swój styl przywództwa.",
        "complete": "ukończone",
        "management points left": "punktów zarządzania pozostało",
        "results": "wyniki",
        "Metric history": "Historia metryk",
        "Decisions and consequences": "Decyzje i konsekwencje",
        "Goal achievement": "Realizacja celów",
        "Managerial skill judgement": "Ocena umiejętności menedżerskich",
        "Customer contracts": "Kontrakty klientów",
        "Starting status": "Stan początkowy",
        "Ending status": "Stan końcowy",
        "Simulation results": "Wyniki symulacji",
        "Turn {turn_number} results": "Wyniki tury {turn_number}",
        "Decisions taken": "Podjęte decyzje",
        "Operational and morale changes": "Zmiany operacyjne i morale",
        "Strategic goal movement": "Ruch celów strategicznych",
        "Financial and capacity changes": "Zmiany finansów i pojemności",
        "Open results summary": "Otwórz podsumowanie wyników",
        "Board not found": "Nie znaleziono planszy",
        "Invalid board": "Nieprawidłowa plansza",
        "This preview was not found.": "Nie udało się znaleźć tego podglądu.",
        "Back to overview": "Wróć do przeglądu",
        "Go over the options and adjust the simulation to your needs.": "Przejrzyj opcje i dostosuj symulację do swoich potrzeb.",
        "Switch color theme": "Przełącz motyw kolorystyczny",
        "Switch to dark mode": "Przełącz na tryb ciemny",
        "Switch to light mode": "Przełącz na tryb jasny",
        "Light": "Jasny",
        "Dark": "Ciemny",
        "English": "Angielski",
        "Polish": "Polski",
        "Polski": "Polski",
        "Account access": "Dostęp do konta",
        "No unique URL is available for this account yet.": "Dla tego konta nie ma jeszcze unikalnego adresu URL.",
        "Unique URL": "Unikalny adres URL",
        "My simulations": "Moje symulacje",
        "New simulation": "Nowa symulacja",
        "Filter simulations": "Filtruj symulacje",
        "Simulation settings": "Ustawienia symulacji",
        "Create a private account": "Utwórz prywatne konto",
        "Use a display name and password. You will get a private access code after signup.": "Użyj nazwy wyświetlanej i hasła. Po rejestracji otrzymasz prywatny kod dostępu.",
        "Back to simulation setup": "Wróć do konfiguracji symulacji",
        "Log in instead": "Zaloguj się zamiast tego",
        "Resume your saved simulation": "Wznów zapisaną symulację",
        "Email or guest code": "E-mail lub kod gościa",
        "Guest access created": "Utworzono dostęp gościa",
        "Save this access code": "Zapisz ten kod dostępu",
        "Use this link to return without sharing an email address.": "Użyj tego linku, aby wrócić bez podawania adresu e-mail.",
        "Continue to simulation setup": "Przejdź do konfiguracji symulacji",
        "Back to home": "Wróć na stronę główną",
        "Join simulation": "Dołącz do symulacji",
        "Enter your guest password": "Wpisz hasło gościa",
        "This guest link is tied to a private code.": "Ten link gościa jest powiązany z prywatnym kodem.",
        "Guest password": "Hasło gościa",
        "Access code:": "Kod dostępu:",
        "Create account": "Załóż konto",
        "Log in": "Zaloguj się",
        "Name": "Nazwa",
        "Password": "Hasło",
        "Admin Panel": "Panel administracyjny",
        "Admin panel": "Panel administracyjny",
        "Operations and usage overview": "Przegląd operacji i użycia",
        "Use this screen to watch users, sessions, and the current state of the simulation.": "Użyj tego ekranu, aby obserwować użytkowników, sesje i bieżący stan symulacji.",
        "Users": "Użytkownicy",
        "Games being played": "Trwające gry",
        "Email templates": "Szablony e-maili",
        "Guest": "Gość",
        "Suspend": "Zawieś",
        "Activate": "Aktywuj",
        "Session": "Sesja",
        "User": "Użytkownik",
        "Scenario": "Scenariusz",
        "Turn": "Tura",
        "Updated": "Zaktualizowano",
        "All": "Wszystkie",
        "In progress": "W trakcie",
        "Closed": "Zamknięte",
        "No simulations yet": "Brak symulacji",
        "Start a new simulation from the game setup page.": "Rozpocznij nową symulację na stronie konfiguracji gry.",
        "Start simulation": "Rozpocznij symulację",
        "Simulation #": "Symulacja #",
        "Status:": "Status:",
        "Remove simulation?": "Usunąć symulację?",
        "This cannot be undone.": "Tego nie można cofnąć.",
        "Remove": "Usuń",
        "Open simulation": "Otwórz symulację",
        "View summary": "Zobacz podsumowanie",
        "Edit settings": "Edytuj ustawienia",
        "Gameplay": "Rozgrywka",
        "Login": "Logowanie",
        "Create account": "Załóż konto",
        "Resume your saved simulation": "Wznów zapisaną symulację",
        "Create a private account": "Utwórz prywatne konto",
        "Use a display name and password. You will get a private access code after signup.": "Użyj nazwy wyświetlanej i hasła. Po rejestracji otrzymasz prywatny kod dostępu.",
        "Save this access code": "Zapisz ten kod dostępu",
        "Use this link to return without sharing an email address.": "Użyj tego linku, aby wrócić bez podawania adresu e-mail.",
        "Continue to simulation setup": "Przejdź do konfiguracji symulacji",
        "Back to home": "Wróć na stronę główną",
        "Log in": "Zaloguj się",
        "Back to simulation setup": "Wróć do konfiguracji symulacji",
        "Email or guest code": "E-mail lub kod gościa",
        "Create account": "Załóż konto",
        "Guest access created": "Utworzono dostęp gościa",
        "Save this access code": "Zapisz ten kod dostępu",
        "Copy URL": "Kopiuj adres URL",
        "Admin panel": "Panel administracyjny",
        "Operations and usage overview": "Przegląd operacji i użycia",
        "Use this screen to watch users, sessions, and the current state of the simulation.": "Użyj tego ekranu, aby obserwować użytkowników, sesje i bieżący stan symulacji.",
        "Users": "Użytkownicy",
        "Games being played": "Trwające gry",
        "Email templates": "Szablony e-maili",
        "Name": "Nazwa",
        "Email": "E-mail",
        "Role": "Rola",
        "Status": "Status",
        "Type": "Typ",
        "Code": "Kod",
        "Actions": "Akcje",
        "Suspend": "Zawieś",
        "Activate": "Aktywuj",
        "Session": "Sesja",
        "User": "Użytkownik",
        "Scenario": "Scenariusz",
        "Turn": "Tura",
        "Updated": "Zaktualizowano",
        "Dismiss": "Zamknij",
        "Confirm action": "Potwierdź akcję",
        "Cancel": "Anuluj",
    }
}

SCENARIO_TRANSLATIONS: dict[str, dict[str, str]] = {
    "pl": {
        "Fast growing product team": "Szybko rosnący zespół produktowy",
        "Fast growth": "Szybki wzrost",
        "Lead Northstar Analytics, a fast growing B2B product team whose customer demand is rising faster than the platform and operating model can absorb. Your job is to balance enterprise delivery, reliability, technical debt, support load, stakeholder trust, and team morale while working toward three strategic goals: scale the team, improve delivery reliability, and remove toil.": "Pokieruj Northstar Analytics, szybko rosnącym zespołem produktowym B2B, w którym popyt klientów rośnie szybciej, niż platforma i model operacyjny są w stanie to wchłonąć. Twoim zadaniem jest równoważenie dostarczania dla klientów enterprise, niezawodności, długu technicznego, obciążenia wsparcia, zaufania interesariuszy i morale zespołu, jednocześnie dążąc do trzech celów strategicznych: powiększyć zespół, poprawić niezawodność dostarczania i usunąć pracę jałową.",
        "Scale the team and prepare for growing demand": "Rozwijaj zespół i przygotuj się na rosnący popyt",
        "Build enough engineering capacity, onboarding discipline, and leadership structure to support larger customers without creating chaos.": "Zbuduj wystarczającą przepustowość inżynierską, dyscyplinę wdrażania nowych osób i strukturę przywództwa, aby obsługiwać większych klientów bez chaosu.",
        "Improve processes to be more reliable and reduce delivery time": "Ulepsz procesy, aby były bardziej niezawodne i skróć czas dostarczania",
        "Make planning, prioritization, quality control, and cross-team coordination predictable enough that the business can trust engineering commitments.": "Spraw, by planowanie, priorytetyzacja, kontrola jakości i koordynacja między zespołami były na tyle przewidywalne, by biznes mógł ufać zobowiązaniom inżynierii.",
        "Remove toil work to grow performance": "Usuń pracę jałową, aby zwiększyć wydajność",
        "Reduce repetitive support, manual operational work, weak automation, and recurring defects so the team can spend more time on valuable engineering work.": "Ogranicz powtarzalne wsparcie, ręczną pracę operacyjną, słabą automatyzację i powracające defekty, aby zespół mógł poświęcać więcej czasu na wartościową pracę inżynierską.",
        "Sales team": "Zespół sprzedaży",
        "Delivery team": "Zespół delivery",
        "Support team": "Zespół wsparcia",
        "Product owner": "Właściciel produktu",
        "Company strategy": "Strategia firmy",
        "Unforeseen external factors": "Nieprzewidziane czynniki zewnętrzne",
    }
}

TURN_TRANSLATIONS: dict[str, dict[int, dict[str, str]]] = {
    "fast_growing_product_team": {
        1: {
            "title": "Pierwszy tydzień triage",
            "decision_prompt": "Co chronisz najpierw: zobowiązanie wobec przychodu, ból klienta czy fokus na dostarczaniu?",
        },
        2: {
            "title": "Presja planu rekrutacji",
            "decision_prompt": "Czy zatrudniasz szybko, spowalniasz, by zbudować onboarding, czy najpierw rozdzielasz bieżące obowiązki?",
        },
        3: {
            "title": "Przelewanie sprintu staje się widoczne",
            "decision_prompt": "Czy tniesz zakres, dodajesz dyscyplinę planowania czy dalej pchasz plan, bo został już obiecany?",
        },
        4: {
            "title": "Powracający incydent dashboardu",
            "decision_prompt": "Czy łatasz objaw, wstrzymujesz pracę nad funkcjami, aby znaleźć przyczynę, czy tworzysz mały zespół niezawodności?",
        },
        5: {
            "title": "Ratowanie demo sprzedażowego",
            "decision_prompt": "Czy wspierasz demo na żywo, ćwiczysz je, przygotowujesz plan wsparcia, czy opóźniasz je, aż produkt będzie bezpieczniejszy?",
        },
        6: {
            "title": "Ręczna praca operacyjna",
            "decision_prompt": "Czy automatyzujesz powtarzalną poprawkę, zostawiasz ręczne działania, czy rotujesz to obciążenie po zespole?",
        },
        7: {
            "title": "Luka w onboardingu nowej osoby",
            "decision_prompt": "Czy przydzielasz mentora, piszesz dokumentację wdrożeniową, czy pozwalasz nowej osobie uczyć się na pracy produkcyjnej?",
        },
        8: {
            "title": "Rozszerza się zakres uprawnień enterprise",
            "decision_prompt": "Czy akceptujesz wymaganie na zamówienie, negocjujesz etapowanie, czy inwestujesz w ogólny model uprawnień?",
        },
        9: {
            "title": "Spada sygnał jakości",
            "decision_prompt": "Czy spowalniasz wydania przez bramki jakości, dodajesz testy do krytycznych ścieżek, czy akceptujesz większe ryzyko defektów?",
        },
        10: {
            "title": "Przegląd zarządu w połowie kampanii",
            "decision_prompt": "Czy prezentujesz optymistyczne zobowiązania, pokazujesz realne ograniczenia, czy skupiasz przegląd na usprawnieniach procesu?",
        },
        11: {
            "title": "Kolejka eskalacji wsparcia rośnie",
            "decision_prompt": "Czy tworzysz rotację eskalacji, wyznaczasz stałego łącznika wsparcia, czy dalej kierujesz sprawy do osób, które już to znają?",
        },
        12: {
            "title": "Spór o własność architektury",
            "decision_prompt": "Czy wyznaczasz jednego odpowiedzialnego właściciela, tworzysz zespół przekrojowy, czy odkładasz decyzję o własności do czasu po wydaniu?",
        },
        13: {
            "title": "Prace wydajnościowe konkurują z funkcjami",
            "decision_prompt": "Czy priorytetyzujesz wydajność, wypuszczasz funkcję, czy dzielisz zespół między oba tematy?",
        },
        14: {
            "title": "Nieoczekiwany incydent u dostawcy chmury",
            "summary": "Incydent u dostawcy chmury powoduje częściową degradację i sprawdza gotowość operacyjną zespołu.",
            "context": "Klienci widzą sporadyczne błędy, wsparcie potrzebuje aktualizacji, a zespół odkrywa, że instrukcje operacyjne są niepełne.",
            "decision_prompt": "Czy skupiasz się na komunikacji z klientami, technicznej mitigacji, czy dyscyplinie procesu po incydencie?",
            "expected_tradeoff": "Mitigacja techniczna ma znaczenie, ale słaba komunikacja może zniszczyć zaufanie nawet wtedy, gdy odzyskasz usługę szybko.",
            "success_hint": "Potraktuj incydent jako problem zarówno techniczny, jak i komunikacyjny.",
            "signal_1": "Strona statusu dostawcy jest niejasna.",
            "signal_2": "Wewnętrzne alerty są hałaśliwe i trudne do interpretacji.",
            "signal_3": "Wsparcie nie ma przygotowanego szablonu komunikatu do klienta.",
        },
        15: {
            "title": "Ostrzeżenie o wypaleniu zespołu",
            "decision_prompt": "Czy zmniejszasz zakres, dodajesz czas na regenerację, czy jedziesz dalej do celu enterprise?",
        },
        16: {
            "title": "Punkt usprawnienia procesu",
            "decision_prompt": "Czy formalizujesz lekki proces, zostawiasz elastyczność, czy narzucasz cięższy model operacyjny?",
        },
        17: {
            "title": "Przegląd gotowości enterprise",
            "decision_prompt": "Czy ogłaszasz gotowość, przedstawiasz etapowy plan gotowości, czy odrzucasz termin?",
        },
        18: {
            "title": "Efekty redukcji pracy jałowej",
            "decision_prompt": "Czy kończysz usuwanie legacy toil, akceptujesz to jako znany koszt, czy odkładasz to po zakończeniu kampanii?",
        },
        19: {
            "title": "Końcowe zobowiązanie dostawy",
            "decision_prompt": "Czy zobowiązujesz się agresywnie, ostrożnie, czy prosisz o jeszcze jeden cykl stabilizacji?",
        },
        20: {
            "title": "Przegląd kampanii",
            "decision_prompt": "Jaki model operacyjny zabierasz do następnego kwartału?",
        },
    }
}

OPTION_TRANSLATIONS: dict[str, dict[str, dict[str, str]]] = {
    "pl": {
        "commit_enterprise_date": {
            "title": "Potwierdź termin enterprise",
            "body": "Chroń impet przychodu, ale zaakceptuj większe ryzyko dostarczania i stabilności.",
            "result": "Sprzedaż dostaje datę, której może używać, ale zespół bierze na siebie więcej ryzyka i zostaje mniej miejsca na niezawodność.",
        },
        "negotiate_scope_for_reliability": {
            "title": "Negocjuj zakres i chroń pracę nad niezawodnością",
            "body": "Zmniejsz natychmiastową pewność dla sprzedaży, jednocześnie poprawiając stan systemu i przewidywalność.",
            "result": "Zobowiązanie staje się mniej agresywne, ale zespół dostaje wystarczająco dużo przestrzeni, by ograniczyć ryzyko operacyjne.",
        },
        "delay_release_one_day": {
            "title": "Opóźnij wydanie o jeden dzień",
            "body": "Zaakceptuj widoczny wpływ na harmonogram, aby dokończyć walidację i zmniejszyć unikane ryzyko.",
            "result": "Interesariusze muszą zaakceptować krótki poślizg, ale wydanie jest bezpieczniejsze i zespół nie tworzy zbędnych poprawek.",
        },
        "ask_for_overtime": {
            "title": "Poproś zespół o nadgodziny",
            "body": "Użyj dodatkowego wysiłku, aby przebrnąć przez natychmiastowy kryzys, wiedząc, że powtórki psują morale i retencję.",
            "result": "Zespół może udźwignąć krótki sprint, ale organizacja zapisuje wzorzec nadgodzin.",
        },
        "trade_quality_for_speed": {
            "title": "Zamień jakość na szybkość",
            "body": "Wypuść produkt ze znanymi brakami jakości, aby zadowolić pilną presję biznesową, akceptując ryzyko klienta i operacji, jeśli stanie się to wzorcem.",
            "result": "Szybsze wydanie daje impet, ale tworzy koszt jakości i większe ryzyko operacyjne.",
        },
        "pause_roadmap_for_customer_pain": {
            "title": "Wstrzymaj roadmapę z powodu bólu klienta",
            "body": "Przenieś fokus na rozwiązanie najbardziej dotkliwego problemu klientów i odetchnij od pędu roadmapy.",
            "result": "Klienci widzą, że zespół reaguje na ich ból, ale część obiecanej roadmapy schodzi na dalszy plan.",
        },
        "support_sales_demo_for_contract": {
            "title": "Wesprzyj sprzedaż podczas demo na żywo",
            "body": "Dołącz inżyniera do sprzedaży, odpowiadaj na pytania techniczne na żywo i spróbuj domknąć kontrakt.",
            "result": "Demo jest bardziej wiarygodne i może pomóc domknąć kontrakt.",
        },
        "rehearse_demo_with_product_owner": {
            "title": "Przećwicz demo z właścicielem produktu",
            "body": "Ustal uczciwą narrację produktu, zanim spotkanie z klientem odsłoni luki w gotowości.",
            "result": "Demo staje się bardziej wiarygodne i mniej ryzykowne dla zespołu.",
        },
        "write_deployment_playbook": {
            "title": "Napisz playbook wdrożeniowy",
            "body": "Opisz kroki wydania, sprawdzenia rolloutów i kryteria rollbacku, aby wdrożenia nie zależały od bohaterstwa.",
            "result": "Zespół zyskuje powtarzalną ścieżkę wdrożenia i mniej niespodzianek w dniu wydania.",
        },
        "create_system_recovery_playbook": {
            "title": "Utwórz playbook odzyskiwania systemu",
            "body": "Zdefiniuj role incydentowe, komunikację i punkty odzyskiwania, aby zespół nie improwizował.",
            "result": "Zespół przestaje improwizować przy każdym incydencie i odzyskuje sprawność z mniejszym chaosem.",
        },
        "train_team_on_sre_practices": {
            "title": "Przeszkol zespół z praktyk SRE",
            "body": "Zorganizuj warsztat z alertowania, reakcji na incydenty i odpowiedzialności za usługę, aby zespół mówił wspólnym językiem.",
            "result": "Zespół buduje wspólny język operacyjny i reaguje spójniej pod presją.",
        },
        "standardize_continuous_integration": {
            "title": "Ustandaryzuj ciągłą integrację",
            "body": "Przepuszczaj każdą zmianę przez te same kontrole buildu i testów, by niezawodność wydania wzrosła wcześniej niż problemy trafią do produkcji.",
            "result": "Zmiany są walidowane bardziej spójnie, więc wydania są mniej ryzykowne.",
        },
        "codify_infrastructure_as_code": {
            "title": "Zapisz infrastrukturę jako kod",
            "body": "Zarządzaj środowiskami i konfiguracją usług w wersjonowanym kodzie, by provisioning i odzyskiwanie były odtwarzalne.",
            "result": "Zespół zyskuje powtarzalność konfiguracji i łatwiejsze odzyskiwanie środowisk.",
        },
        "adopt_new_technology": {
            "title": "Wprowadź nową technologię do inicjatywy",
            "body": "Zrównoważ innowację i przyszłe możliwości z kosztem nauki, dojrzałością operacyjną i ryzykiem dostarczania.",
            "result": "Zespół wchodzi w nową technologię z większym potencjałem, ale też z kosztem nauki i ryzyka.",
        },
        "allocate_developers_across_work": {
            "title": "Przydziel programistów między funkcje, wsparcie, utrzymanie i innowacje",
            "body": "Zresetuj podział pojemności, aby pokazać rzeczywisty kompromis między konkurującymi strumieniami pracy.",
            "result": "Zespół widzi, gdzie naprawdę idzie jego pojemność, i łatwiej negocjuje priorytety.",
        },
        "assign_more_engineers_late_project": {
            "title": "Przydziel więcej inżynierów do opóźnionego projektu",
            "body": "Dodaj ludzi do inicjatywy, która się ślizga, akceptując koszt koordynacji i możliwe spowolnienie.",
            "result": "Dodatkowe ręce pomagają, ale koordynacja staje się trudniejsza.",
        },
        "automate_toil_and_observability": {
            "title": "Zautomatyzuj pracę jałową i popraw obserwowalność",
            "body": "Rozwiąż powtarzalną ręczną pracę, hałaśliwe alerty i brak widoczności, aby kolejne tygodnie były mniej reaktywne.",
            "result": "Mniej ręcznych działań i lepszy wgląd odciążają zespół.",
        },
        "commit_enterprise_date": {
            "title": "Potwierdź termin enterprise",
            "body": "Chroń impet przychodu, ale zaakceptuj większe ryzyko dostarczania i stabilności.",
            "result": "Sprzedaż dostaje datę, której może używać, ale zespół bierze na siebie więcej ryzyka i zostaje mniej miejsca na niezawodność.",
        },
        "commit_realistic_slos": {
            "title": "Ustal realistyczne cele poziomu usług",
            "body": "Wyznacz oczekiwania dotyczące niezawodności, które są wartościowe dla klientów i możliwe do utrzymania przez zespół.",
            "result": "Zespół ma jaśniejsze i bardziej obronione oczekiwania dotyczące niezawodności.",
        },
        "dedicate_effort_to_support_tickets": {
            "title": "Przeznacz czas inżynierii na zgłoszenia wsparcia",
            "body": "Zarezerwuj jawnie pojemność na ból klienta zamiast ukrywać przerwania pracy przez wsparcie.",
            "result": "Zgłoszenia wsparcia stają się widoczną częścią pracy, a nie ukrytym długiem.",
        },
        "delay_release_one_day": {
            "title": "Opóźnij wydanie o jeden dzień",
            "body": "Zaakceptuj widoczny wpływ na harmonogram, aby dokończyć walidację i zmniejszyć unikane ryzyko.",
            "result": "Interesariusze muszą zaakceptować krótki poślizg, ale wydanie jest bezpieczniejsze i zespół nie tworzy zbędnych poprawek.",
        },
        "escalate_incident_to_executives": {
            "title": "Eskaluj poważny incydent do kierownictwa",
            "body": "Uczyń wpływ organizacyjny widocznym i uzgodnij komunikację, zanim incydent stanie się polityczny.",
            "result": "Kierownictwo rozumie wagę problemu i wspiera dalsze działania.",
        },
        "hire_two_senior_engineers_this_quarter": {
            "title": "Wykorzystaj budżet na zatrudnienie dwóch doświadczonych inżynierów",
            "body": "Ruszaj szybko, póki budżet jest dostępny, akceptując obciążenie onboardingu i mniejszy nacisk na funkcje w krótkim terminie.",
            "result": "Zespół zyskuje przyszłą pojemność, ale teraz musi przejść przez onboarding.",
        },
        "implement_security_recommendations": {
            "title": "Wdróż rekomendacje bezpieczeństwa bez zwłoki",
            "body": "Postaw na ograniczenie ryzyka, mimo że konkuruje to z bieżącą pracą nad dostarczaniem.",
            "result": "Poziom ryzyka spada, choć część planów musi poczekać.",
        },
        "interrupt_planned_work_for_incident": {
            "title": "Przerwij planowaną pracę z powodu pilnego problemu produkcyjnego",
            "body": "Zdecyduj, że widoczny ból klienta uzasadnia przełączenie kontekstu z zaplanowanej roadmapy.",
            "result": "Incydent dostaje uwagę, ale planowana praca zwalnia.",
        },
        "invest_in_scaling_system": {
            "title": "Zainwestuj w skalowanie zespołu i systemu operacyjnego",
            "body": "Poświęć ten tydzień na jasność zatrudnienia, onboarding, własność i procesy, które pozwalają zespołowi absorbować popyt.",
            "result": "Zespół lepiej znosi wzrost, bo ma więcej struktury.",
        },
        "limit_enterprise_customization": {
            "title": "Ogranicz customizację enterprise",
            "body": "Postaw granice na jednorazową pracę dla enterprise, aby uniknąć nieutrzymywalnego rozjechania produktu.",
            "result": "Mniej wyjątków ułatwia utrzymanie spójnego produktu.",
        },
        "optimize_for_speed_quality_or_cost": {
            "title": "Jawnie wybierz szybkość, jakość albo koszt dla tej inicjatywy",
            "body": "Nazwij kompromis wprost, aby interesariusze wiedzieli, czego nie da się optymalizować jednocześnie.",
            "result": "Rozmowa o priorytetach staje się bardziej konkretna.",
        },
        "postpone_demo_and_reset_scope": {
            "title": "Przełóż demo i zresetuj zakres",
            "body": "Uniknij pośpiesznego momentu z klientem i wykorzystaj czas na ułożenie bezpieczniejszej wersji historii.",
            "result": "Zespół zyskuje oddech, a demo wraca z lepszym zakresem.",
        },
        "prepare_ceo_hiring_onboarding_plan": {
            "title": "Przygotuj plan zatrudnienia i onboardingu dla CEO",
            "body": "Pokaż CEO model pojemności, który łączy dwóch seniorów z własnością, onboardingiem i krótkoterminowymi kompromisami dostaw.",
            "result": "Kierownictwo widzi, że zatrudnienie to zmiana systemowa, nie tylko etat.",
        },
        "prepare_demo_support_runbook": {
            "title": "Przygotuj plan wsparcia dla demo",
            "body": "Opisz odpowiedzi awaryjne, znane luki i plan wsparcia, aby spotkanie na żywo wyglądało na kontrolowane.",
            "result": "Demo staje się bardziej przewidywalne i mniej podatne na improwizację.",
        },
        "prioritize_customer_specific_feature": {
            "title": "Priorytetyzuj funkcję dla konkretnego klienta zamiast pracy roadmapy",
            "body": "Zaakceptuj ryzyko rozjechania produktu, by chronić krótko-terminową szansę klienta lub ekspansji.",
            "result": "Krótko-terminowy deal wygrywa z czystością produktu, ale rośnie ryzyko wyjątków.",
        },
        "prioritize_hiring_over_contractors": {
            "title": "Postaw na zatrudnianie zamiast outsourcingu lub kontraktorów",
            "body": "Buduj długoterminową zdolność zespołu zamiast kupować krótkoterminową przepustowość.",
            "result": "Zespół rośnie w kompetencjach, ale nie od razu w dowożeniu.",
        },
        "redistribute_ownership_before_hiring": {
            "title": "Przeorganizuj własność przed zatrudnianiem",
            "body": "Wyjaśnij, kto odpowiada za kluczowe obszary, zanim dodasz ludzi, aby zmniejszyć chaos, ale ryzykować okno na zatrudnienie.",
            "result": "Zespół ma jaśniejszą własność, choć proces trwa dłużej.",
        },
        "release_behind_feature_flag": {
            "title": "Wypuść za feature flagą",
            "body": "Daj biznesowi postęp, ograniczając ryzyko rollout'u i zapewniając engineeringowi bezpieczny fallback.",
            "result": "Możesz uruchamiać stopniowo i wycofać się bez większego chaosu.",
        },
        "remove_scope_to_hit_date": {
            "title": "Usuń zakres, aby dotrzymać daty wydania",
            "body": "Wynegocjuj kompromisy funkcjonalne z Product i Delivery, zamiast udawać, że pełny zakres nadal jest realny.",
            "result": "Termin staje się osiągalny, ale pełny zakres musi ustąpić.",
        },
        "replace_vendor_dependency": {
            "title": "Zastąp ryzykowną zależność od dostawcy",
            "body": "Ogranicz uzależnienie od dostawcy i ryzyko niezawodności, akceptując koszt migracji i krótkoterminowy wydatek.",
            "result": "Większa kontrola nad systemem, ale kosztem pracy migracyjnej.",
        },
        "respond_to_staff_absence": {
            "title": "Dostosuj zobowiązania po nieoczekiwanej nieobecności członka zespołu",
            "body": "Przepriorytetyzuj własność i zobowiązania zamiast ukrywać utratę pojemności.",
            "result": "Zespół robi korektę planu zamiast spalać resztki pojemności.",
        },
        "support_sales_demo_for_contract": {
            "title": "Wspieraj Sales podczas demo na żywo",
            "body": "Dołącz inżyniera do Sales, odpowiadaj na pytania techniczne na żywo i spróbuj domknąć kontrakt.",
            "result": "Demo jest bardziej wiarygodne i może domknąć kontrakt.",
        },
        "trade_quality_for_speed": {
            "title": "Zamień jakość na szybkość",
            "body": "Wypuść produkt ze znanymi brakami jakości, aby zadowolić pilną presję biznesową, akceptując ryzyko klienta i operacji, jeśli stanie się to wzorcem.",
            "result": "Szybsze wydanie daje impet, ale tworzy koszt jakości i większe ryzyko operacyjne.",
        },
    }
}


def normalize_locale(locale: str | None) -> str:
    normalized = (locale or DEFAULT_LOCALE).lower().strip()
    return normalized if normalized in SUPPORTED_LOCALES else DEFAULT_LOCALE


@contextmanager
def use_locale(locale: str | None) -> Iterator[str]:
    token = _current_locale.set(normalize_locale(locale))
    try:
        yield _current_locale.get()
    finally:
        _current_locale.reset(token)


def set_locale(locale: str | None) -> str:
    normalized = normalize_locale(locale)
    _current_locale.set(normalized)
    return normalized


def current_locale() -> str:
    return _current_locale.get()


def t(text: str, *, locale: str | None = None, **kwargs) -> str:
    active_locale = normalize_locale(locale or current_locale())
    translated = UI_TRANSLATIONS.get(active_locale, {}).get(text, text)
    if kwargs:
        return translated.format(**kwargs)
    return translated


def translate_scenario_value(value: str, *, locale: str | None = None) -> str:
    active_locale = normalize_locale(locale or current_locale())
    return SCENARIO_TRANSLATIONS.get(active_locale, {}).get(value, value)


def translate_turn_value(scenario_key: str, turn_number: int, field: str, value: str, *, locale: str | None = None) -> str:
    active_locale = normalize_locale(locale or current_locale())
    return TURN_TRANSLATIONS.get(scenario_key, {}).get(turn_number, {}).get(field, translate_scenario_value(value, locale=active_locale))


def translate_option(option_key: str, field: str, value: str, *, locale: str | None = None) -> str:
    active_locale = normalize_locale(locale or current_locale())
    return OPTION_TRANSLATIONS.get(active_locale, {}).get(option_key, {}).get(field, value)
