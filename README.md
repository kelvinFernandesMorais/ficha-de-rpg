# 🎲 Criador e Gerenciador de Fichas de RPG

Uma aplicação web completa para criar, armazenar, gerenciar e jogar com fichas de RPG de forma guiada e interativa.

---

## 📌 O Projeto
Um site que cria e armazena sua ficha de RPG passo a passo, calculando automaticamente atributos, estatísticas de classe e bônus de perícias, além de permitir rolagens de dados e acompanhamento em tempo real durante as sessões.

---

## 💡 Por que escolhi esse projeto?
* **Utilidade prática:** Criado para facilitar a organização das mesas de RPG com meus amigos, adaptando-se facilmente a regras próprias ou sistemas genéricos.
* **Alternativa acessível:** Uma solução simples e direta para quem busca uma ferramenta leve na web, especialmente considerando o fim do **C.R.I.S**.

---

## 🧩 Qual problema ele resolve?
* **Complexidade na criação:** Elimina a dificuldade de montar e calcular uma ficha do zero, guiando o jogador etapa por etapa com regras claras e validações automáticas.
* **Acessibilidade e praticidade:** Substitui a necessidade de fichas impressas, permitindo acessar, editar e atualizar status de qualquer dispositivo com navegador.

---

## 🎯 Funcionalidades e Objetivos

### Criação Guiada de Personagem
* **Distribuição de Atributos:** Sistema interativo de pontos com validação de limites mínimos, máximos e soma total.
* **Escolha de Classes:** Seleção de classe com cálculo automático de bônus iniciais e progressão por nível.
* **Personalidades Base:** Escolha de traços que influenciam a interpretação e concedem perícias automáticas.
* **Perícias:** Seleção de perícias treinadas com cálculo automático de bônus para testes.
* **Identidade e Conta:** Registro de nome, personalidade, aparência e história vinculados a e-mail e senha em banco de dados SQLite.

### Painel de Jogo e Gerenciamento
* **Barras Interativas:** Controle rápido (valores atuais e máximos) para **Saúde**, **Saúde Mental** e **Pontos de Habilidade**.
* **Progressão de Nível:** Subida e descida de nível recalculando automaticamente os status conforme a classe.
* **Rolagem de Dados (d20):** Rolador integrado que aplica vantagem/desvantagem de acordo com o atributo e soma o bônus da perícia selecionada.
* **Edição Livre:** Possibilidade de editar textos, atributos e adicionar ou remover perícias com bônus personalizados.
* **Em desenvolvimento / Roadmap:**
  * Habilidades especiais de classe
  * Sistema de inventário e equipamentos

---

## 🛠️ Tecnologias e Bibliotecas Utilizadas
* **Python 3.14**
* **Flask** (rotas, templates Jinja2 e gerenciamento de sessão)
* **SQLite3** (armazenamento local de usuários e fichas)
* **HTML5, CSS3 e JavaScript** (interface responsiva e atualização dinâmica sem recarregamento)

---


## ✨ Inspirações
* **C.R.I.S — Ordem Paranormal:** Pela praticidade e organização visual das fichas.
* **D&D Beyond:** Pela interatividade na criação guiada e rolagem integrada na ficha.
