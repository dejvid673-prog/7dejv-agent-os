# Rejestry

- skills.json — jedyne źródło ścieżek i nazw kanonicznych Skills.
- capabilities.json — domeny, role, wymagania, braki, kandydaci i stan runtime.
- agents.json — kanoniczne kontrakty agentów.
- workflows.json — kanoniczne procedury.
- repositories.json — stan repozytoriów.

Nie utrzymujemy oddzielnej biblioteki promptów. Dane wejściowe zadań i przypadki testowe mogą zawierać tekst polecenia. Status CANONICAL_SOURCE oznacza istniejącą definicję, nie zainstalowaną umiejętność.

- tool-contracts.json — proposed logical operations, effects and eligible roles; all bindings remain unverified except observed CLI help. Not an ACL or credential store.
