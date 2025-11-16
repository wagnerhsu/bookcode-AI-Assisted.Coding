#!/usr/bin/env python3

iban_lengths = {
    'AT': 20,  
    'DE': 22,  
    'CH': 21, 
}

def is_valid_iban(iban):
    iban = iban.replace(' ', '').upper()
    country_code = iban[:2]
    if country_code not in iban_lengths:
        print('Country code not found')
        return False
    elif len(iban) != iban_lengths[country_code]:
        print('IBAN length is incorrect')
        return False
    iban = iban[4:] + iban[:4]
    digit_string = ''
    for c in iban:
        if c.isdigit():
            digit_string += c
        else:
            digit_string += str(ord(c) - 55)
    return int(digit_string) % 97 == 1

if __name__ == "__main__":
    iban = 'AT483200000012345864'
    if is_valid_iban(iban):
        print('IBAN is valid')
    else:
        print('IBAN is invalid')