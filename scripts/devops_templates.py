"""Opt-in DEV deployment workflows for synthetic knowledge index only.
Configure actual isolated runner, protected environment and federated identity before use.
"""
def github_cd():
    return '''name: Knowledge foundation - controlled synthetic DEV release
on:
  workflow_dispatch:
permissions:
  contents: read
jobs:
  build:
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
        with:
          persist-credentials: false
      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0
        with:
          python-version: '3.11'
      - run: python -m pip install 'pytest>=8,<9'
      - run: python -m pytest -q tests/unit/test_knowledge_foundation.py
      - run: python -m scripts.knowledge_publish prepare --directory knowledge-release --revision "$GITHUB_SHA"
      - uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4.6.2
        with:
          name: knowledge-release
          path: |
            knowledge-release/index.json
            knowledge-release/upload.json
            knowledge-release/report.json
            knowledge-release/release.json
          if-no-files-found: error
  deploy-dev:
    needs: build
    if: github.ref == 'refs/heads/main'
    environment: knowledge-dev
    # Approved private-network runner; provision and restrict it to this protected workflow.
    runs-on: [self-hosted, linux, knowledge-dev]
    permissions:
      contents: read
      id-token: write
    concurrency:
      group: knowledge-dev
      cancel-in-progress: false
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
        with:
          persist-credentials: false
      - uses: actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093 # v4.3.0
        with:
          name: knowledge-release
          path: knowledge-release
      - run: python -m scripts.knowledge_publish validate --directory knowledge-release --revision "$GITHUB_SHA"
      - uses: azure/login@a457da9ea143d694b1b9c7c869ebb04ebe844ef5 # v2.3.0
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }}
      - name: Publish new synthetic DEV index (no alias change)
        env:
          SEARCH_SERVICE: ${{ vars.SEARCH_SERVICE }}
        run: python -m scripts.knowledge_publish publish --directory knowledge-release --revision "$GITHUB_SHA" --service "$SEARCH_SERVICE" --confirm-dev
'''

def azure_cd():
    return '''# Create a separate manually queued pipeline for this file. No PR or CI trigger.
trigger: none
pr: none
stages:
- stage: Build
  condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
  jobs:
  - job: Package
    pool:
      vmImage: ubuntu-latest
    steps:
    - checkout: self
      persistCredentials: false
    - task: UsePythonVersion@0
      inputs:
        versionSpec: '3.11'
    - bash: python -m pip install 'pytest>=8,<9'
    - bash: python -m pytest -q tests/unit/test_knowledge_foundation.py
    - bash: |
        set -euo pipefail
        python -m scripts.knowledge_publish prepare --directory knowledge-release --revision "$BUILD_SOURCEVERSION"
        mkdir -p "$(Build.ArtifactStagingDirectory)/knowledge-release"
        cp knowledge-release/{index,upload,report,release}.json "$(Build.ArtifactStagingDirectory)/knowledge-release/"
    - publish: $(Build.ArtifactStagingDirectory)/knowledge-release
      artifact: knowledge-release
- stage: Deploy_DEV
  dependsOn: Build
  condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
  jobs:
  - deployment: Knowledge_DEV
    environment: knowledge-dev
    pool:
      name: knowledge-dev
    strategy:
      runOnce:
        deploy:
          steps:
          - checkout: self
            persistCredentials: false
          - download: current
            artifact: knowledge-release
          - bash: python -m scripts.knowledge_publish validate --directory "$(Pipeline.Workspace)/knowledge-release" --revision "$BUILD_SOURCEVERSION"
          - task: AzureCLI@2
            inputs:
              azureSubscription: dea-knowledge-dev-wif
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                set -euo pipefail
                python -m scripts.knowledge_publish publish --directory "$(Pipeline.Workspace)/knowledge-release" --revision "$BUILD_SOURCEVERSION" --service "$SEARCH_SERVICE" --confirm-dev
            env:
              SEARCH_SERVICE: $(SEARCH_SERVICE)
'''
