#!/usr/bin/env python3

def get_iban_lengths():
    return {
        'AT': 20,  # Austria
        'DE': 22,  # Germany
        'CH': 21,  # Switzerland
    }

def validate_country_code(iban, iban_lengths):
    country_code = iban[:2]
    if country_code not in iban_lengths:
        print('Country code not found')
        exit()
    return country_code

def validate_iban_length(iban, country_code, iban_lengths):
    if len(iban) != iban_lengths[country_code]:
        print('IBAN length is incorrect')
        exit()

def rearrange_iban(iban):
    return iban[4:] + iban[:4]

def convert_iban_to_digits(iban):
    digit_string = ''
    for c in iban:
        if c.isdigit():
            digit_string += c
        else:
            digit_string += str(ord(c) - 55)
    return digit_string

def check_iban_validity(digit_string):
    if int(digit_string) % 97 == 1:
        print('IBAN is valid')
    else:
        print('IBAN is invalid')

def main():
    iban = 'AT483200000012345864'
    iban = iban.replace(' ', '').upper()
    
    iban_lengths = get_iban_lengths()
    country_code = validate_country_code(iban, iban_lengths)
    validate_iban_length(iban, country_code, iban_lengths)
    
    rearranged_iban = rearrange_iban(iban)
    digit_string = convert_iban_to_digits(rearranged_iban)
    
    check_iban_validity(digit_string)

if __name__ == "__main__":
    main()