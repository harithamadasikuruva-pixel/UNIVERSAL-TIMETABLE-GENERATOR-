# Universal Time Table Generator

Clash-free timetable generator for any number of classes.

## Features
- Type any number of classes (up to 30)
- Type any number of periods per day
- Enter Subject - Faculty for every class
- No faculty clash: one faculty will not come in two classes at the same time
- Lunch break option
- Saturday option
- Change any period later, with clash checking
- Download the timetable as PDF
- Colour timetable, scroll sideways to see all periods

## How to use
1. Enter the number of classes
2. Enter the number of periods per day
3. Enter Subject - Faculty in each line for every class
4. Click Generate Timetable
5. To change a period, tick "Do you want any changes?", select class, day and period, enter the new Subject - Faculty and click Update Change
6. Click Prepare PDF to download the PDF

## Files in this repository
- timetable.py : main code (for GitHub)
- requirements.txt : packages needed to run the code

## Packages
- gradio
- reportlab
