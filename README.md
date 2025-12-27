# BIIS Decoder

Decoder FFSK BIIS 1200 per radio selettive, con visualizzazione dello spettro in tempo reale.

## Funzionalità

- Visualizzazione spettro audio in tempo reale (1200 Hz e 1800 Hz)
- Filtri passa-banda BIIS integrati
- Demodulazione FFSK con estrazione dei bit
- Compatibile con schede audio reali e VB-Cable
- Riduzione input overflow e gestione stereo/mono

## Requisiti

- Python 3.10+ (consigliato 3.11)
- Windows o Linux
- Librerie Python:
  - numpy
  - scipy
  - matplotlib
  - sounddevice

## Installazione

1. Clona il repository:

```bash
git clone https://github.com/TUO-USERNAME/biis_decoder.git
cd biis_decoder
```
2. Crea un ambiente virtuale:
```bash
python -m venv venv
```
3. Attiva il venv:
  Windows (cmd):
```bash
venv\Scripts\activate
```
Linux/macOS:
```bash
source venv/bin/activate
```
4. Installa le librerie:
```bash
pip install -r requirements.txt
```
## Uso
1. Avvia lo spettro con demodulazione:
```bash
python spectrum.py
```
2. Scegli il dispositivo audio input dalla lista visualizzata.

3. Trasmetti BIIS dalla radio o da un file WAV collegato a VB-Cable.

4. Guarda lo spettro e i bit estratti stampati sul terminale.

## Note

Assicurati di disabilitare AGC e effetti software sul dispositivo audio.
Per test con VB-Cable, imposta un generatore audio o player che scriva sul cavo.
