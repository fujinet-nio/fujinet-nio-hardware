# Draft for Microchip technical support

**Subject — MIC2790 TSOT-23-6 open-drain order code and marking**

We need three 400 mV supervisors with active-low open-drain outputs sharing one 10 kΩ pull-up to 3.3 V. Our proposed device is MIC2790N-04VD6-TR.

The Micrel ordering table lists N as active-low open drain with marking 9NB and H as active-high push-pull with marking 9LC. DS20007151A section 10 instead assigns H to open drain and N to active-high push-pull. Its example describes MIC2790N-04VDG-TR as open drain.

Please confirm the current orderable code, package top marking, pin 1 polarity and drive type, and whether the N and H suffixes have ever changed electrical meaning. Is the TSOT pin order /RESET, GND, /MR, CTH, SNS, VDD correct for that part? Please confirm whether three such outputs may be wired together, any restrictions during VDD collapse or with SNS biased while VDD is off, and the applicable fault delay limits for a slowly falling SNS input. A corrected ordering table or erratum would be helpful.
