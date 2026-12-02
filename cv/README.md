# Currículos por vaga

- `base_cv.py`: o currículo base (EN e PT). Toda mudança de fato (cargo, número, projeto novo) entra aqui.
- `tailor.py`: uma variação por vaga. Muda só título, resumo, ordem e palavras dos bullets e das competências, para espelhar a linguagem da vaga. Regra: reescrever e reordenar fatos verdadeiros, nunca acrescentar o que não aconteceu.
- `render.js`: transforma o HTML em PDF A4 (texto selecionável, sem tabelas nem colunas, para passar no ATS).

```
python3 tailor.py kraken                      # gera out/Erick_Teixeira_CV_Kraken.html
node render.js out/Erick_Teixeira_CV_Kraken.html
```

Para uma vaga nova: copie o bloco de uma variação em `tailor.py`, troque a chave e o texto, e rode os dois comandos.
