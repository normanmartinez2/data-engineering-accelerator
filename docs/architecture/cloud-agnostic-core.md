# Architecture — technology-neutral initialization

```mermaid
flowchart TD
  A[Codex / Claude Code] --> B[Common agentic engineering core]
  B --> C[Neutral factory: no cloud selected]
  C --> D{Explicit cloud + platform}
  D --> E[AWS Glue reference pack]
  D --> F[Azure Native starter]
  D --> G[Microsoft Fabric starter]
  D --> H[Azure Databricks starter]
  E --> I[One selected customer repository]
  F --> I
  G --> I
  H --> I
  I --> J[Human G0-G6 and runtime-specific evidence]
```

The factory retains one repository and isolated provider templates. The initializer copies an explicit allowed inventory, not the entire workspace. No active platform defaults. Customer project includes common code/specifications/skills and only selected pack. No copied user workpack or credentials. Registry validates cloud/platform/profile and performs static dispatch; local actions cannot deploy. AWS retains source and Terraform; Azure starters have real source templates and local engineering utilities, not provisioned resources. Databricks official skills are optional reviewed dependencies. Fabric uses capacity/workspace/OneLake item lifecycle, not assumed AzureRM deployment. See profile guide and ADR 008. Each cloud requires independent runtime and security validation.
