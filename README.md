# 7DEJV Agent OS

Centralne repozytorium współdzielonych definicji agentów, Skills, workflow, reguł i testów. Kod domenowy i dane firmowe pozostają w swoich źródłach prawdy. To repozytorium jest publiczne — żadnych prywatnych danych, kluczy, danych klientów ani konfiguracji produkcyjnej.

## Zacznij tutaj

- [Skills — 12 domen i katalog](skills/README.md)
- [Agenci — role i kolejność rozwoju](agents/README.md)
- [Mapa kompetencji](registry/capabilities.json)
- [Zewnętrzne źródła i kandydaci](candidates/upstream/README.md)
- [Własne kandydaty](candidates/skills/README.md)
- [Zasady działania](AGENTS.md) i [źródła prawdy](SOURCE_OF_TRUTH.md)

## Organizacja

| Katalog | Funkcja |
|---|---|
| agents/ | Kanoniczne kontrakty odpowiedzialności |
| skills/ | Pakiety według domen; jedna nazwa globalnie |
| workflows/ | Powtarzalne procedury i bramki |
| registry/ | Rejestry maszynowe, mapa kompetencji |
| schemas/ | Kontrakty danych |
| policies/ | Reguły i bezpieczeństwo |
| candidates/ | Kandydaci HOLD, poza aktywnym katalogiem |
| scripts/ i tests/ | Deterministyczne narzędzia i testy |
| docs/ i inventory/ | Decyzje, historia i dowody |
| tasks/ i templates/ | Kontrakty przekazania pracy |

Nie utrzymujemy osobnej biblioteki promptów. Powtarzalne instrukcje należą do Skills/workflow; tekst wejściowy zadania i przypadki ewaluacji nie są osobnym źródłem zasad.

## Kolejność

Hermes i jakość (P0) → sprzedaż, SEO i rentowność (P1) → pozostałe role (P2). Nie projektuj wielu agentów, jeśli jeden współdzielony Skill rozwiązuje problem.

Kanoniczna definicja nie oznacza aktywacji. Runtime ma własny mechanizm odkrywania i uprawnienia. Weryfikuj rzeczywisty sposób instalacji w docelowej wersji Hermes/Codex. Nie kopiuj całych katalogów ani nie importuj automatycznie niezweryfikowanych źródeł. Przeniesione ścieżki są w docs/archive/skill-path-migration-2026-12-02.json.

## Walidacja

GitHub Actions uruchamia walidatory rejestrów, archiwum, domen, kandydatów i testy jednostkowe. Lokalnie: python -m unittest discover -s tests -v oraz skrypty validate_* opisane w scripts/README.md. Wynik statyczny nie dowodzi przewagi w rzeczywistych zadaniach.

[Polityka pozyskiwania Skills](docs/decisions/skill-intake-and-prompt-minimalism-2026-12-02.md) · [Decyzja o organizacji domen](docs/decisions/skill-domains-2026-12-02.md).

## Wspólny fundament wykonawczy

[Architektura kontraktów](docs/architecture/OPERATING_FOUNDATION.md) · [Mapowanie na Hermes](docs/architecture/HERMES_RUNTIME_MAPPING.md) · [Uprawnienia](policies/runtime-access.md) · [Routing modeli](policies/model-routing.md) · [Przykłady offline](templates/foundation/README.md). Nie powielamy natywnej kolejki Hermes Kanban. Fabryka tworzy wyłącznie profile DRAFT; wszystkie integracje wymagają osobnej walidacji runtime.

## Plugin Suite — wspolne rozszerzenia

[Mapa odpowiedzialnosci, kolejnosc i bramki jakosci](docs/architecture/PLUGIN_SUITE.md) — punkt startowy przed budowa rozszerzen OpenLinker, Hermes, Codex i Work. [Pilot](docs/architecture/WORKSPACE_PILOT.md) pozostaje testowy. Liczba endpointow API nie jest liczba aktywnych narzedzi MCP.
