---
id: fiber-sim
title: Методы компенсации искажений в волоконно-оптической линии
description: Сравнение SSFM-моделирования и методов компенсации (baseline, CDC, CDC+Volterra, DBP) по BER/EVM
git_repo: true
git_sync_branch: koi/research
format: koi/1
---

# direction: n-fiber-compensation

Методы компенсации искажений в волоконно-оптической линии

Изучение и сравнение методов компенсации хроматической дисперсии и нелинейных искажений в волоконно-оптической линии связи. Источник темы — пользователь; инженерная реализация и конфигурация — `README.md`, `config.py`, `main.py`.

## program: p-ssfm-compare

Сравнение компенсации на SSFM-модели линии

Известная схема сравнения: прямой SSFM (`channel_ssfm.py`, 5 пролётов по 80 км), ASE-шум (`impairments.py`, OSNR 25 дБ) и четыре метода в едином прогоне (`main.py`): `baseline`, `CDC`, `CDC+Volt`, `DBP`. Параметры сигнала: QPSK/16QAM, 32 GBd, 4 отсчёта на символ, свип мощности запуска −5…+10 dBm.

### method: m-power-sweep

Свип мощности: BER/EVM для baseline, CDC, CDC+Volt, DBP

Первый метод по выбору пользователя: общий протокол свипа мощности запуска с расчётом BER и EVM (дБ) для всех четырёх реализованных методов и построением графиков BER/EVM от мощности и созвездий (`main.py`, `metrics.py`, `plots.py`). Задачи и прогоны размещаются в канбане метода.

<!-- koi:kanban board-m-power-sweep -->
| backlog | running | done |
| --- | --- | --- |
| | | |
