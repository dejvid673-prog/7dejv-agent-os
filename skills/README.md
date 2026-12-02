# Skills — kanoniczna biblioteka 7DEJV

Jedna definicja na kompetencję, niezależnie od liczby agentów. `skills/<domain>/<skill>/SKILL.md` to pakiet źródłowy, nie automatyczna instalacja.

## Domeny

| Domena | Kanoniczne Skills | Wymagania kompetencji |
|---|---:|---:|
| [Koordynacja agentów](01-orchestration/README.md) | 6 | 3 |
| [Jakość i ewaluacje](02-quality-evaluation/README.md) | 8 | 3 |
| [Bezpieczeństwo i zgodność](03-security-compliance/README.md) | 3 | 6 |
| [Wiedza i dane](04-knowledge-data/README.md) | 5 | 5 |
| [Badania i R&D](05-science-rd/README.md) | 3 | 6 |
| [Rozwój produktów i grafika](06-product-design/README.md) | 5 | 4 |
| [Sprzedaż i marketing](07-sales-marketing/README.md) | 3 | 6 |
| [Handel i integracje](08-commerce-integrations/README.md) | 0 | 4 |
| [Logistyka i zakupy](09-logistics-procurement/README.md) | 0 | 4 |
| [Finanse i rentowność](10-finance/README.md) | 0 | 3 |
| [Inżynieria i automatyzacja](11-engineering-automation/README.md) | 0 | 5 |
| [Obsługa klienta i edukacja](12-customer-education/README.md) | 0 | 3 |

## Jak dodawać Skill

1. Najpierw wyszukaj identyfikator w rejestrze i istniejące rozwiązania lokalne/upstream.
2. Kandydat trafia do ../candidates/skills/ albo rejestru upstream; nie jest aktywny.
3. Sprawdź licencję, cały pakiet, uprawnienia, konflikt i testy zachowania.
4. Promuj do właściwej domeny i uaktualnij rejestr; nie duplikuj dla kolejnego agenta.
5. Ustal docelową ścieżkę instalacji i potwierdź odkrywanie w runtime osobno.

## Rejestry

- [Kanoniczne Skills](../registry/skills.json)
- [Mapa kompetencji i przyszłych agentów](../registry/capabilities.json)
- [Zewnętrzni kandydaci](../candidates/upstream/registry.json)
- [Lokalnie opracowane kandydaty](../candidates/skills/README.md)
- [Mapa migracji ścieżek](../docs/archive/skill-path-migration-2026-12-02.json)

Nie wczytuj całego repozytorium do kontekstu. Nazwa i opis służą routingowi; treść i zasoby dopiero po wyborze.

## Skill quality review

[Review rules and first revision](../docs/decisions/skill-quality-correction-2026-12-02.md): targeted triggers, minimal context, tested deterministic helpers and separate quality/efficiency evaluation. Static validation is not runtime approval.
