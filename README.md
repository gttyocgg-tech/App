# DarkFarm

Producao de video faceless com checagem factual, travas de repeticao e aprovacao humana.

## Subir

```bash
bash tools/termux_setup.sh
nano backend/.env
bash tools/termux_run.sh
python tools/fumaca.py
python tools/e2e.py
```

## Gerar o APK (app do celular)

1. Crie um repositorio no GitHub e envie esta pasta (`git init`, `git add .`, `git commit`, `git push`).
2. Abra a aba **Actions**, escolha **build-apk** e clique em **Run workflow** (ou faca um push).
3. Quando terminar (15 a 30 min na primeira vez), baixe o artefato **darkfarm-apk** e instale o `.apk` no celular.
4. No app, aba Config: URL `http://127.0.0.1:8000` e a `API_KEY` do `backend/.env`.
