import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

val = {'paymentResult': '2i+CHy9eUP/JpqajcaMcfOiyXT+6dA8J0pJdnQqwNuWtJVe6e2KPvq9i5oelrj0ig+EQpwedI37w1PD/Em2oijDj7+Qg53VjvOHu2gvBdcwni1AvIlDPr/paqZnyys6yzQYQkKXA4bu/yUYIM4bygUJS0RKHECXEEo5yEGqeRWndAETAZwikFiFN/B4FnnB3GBHIEZxQhWR+g97lIzmFdEG+0RINQprDzRL4YYXSc2SpdpEotQAh3NQwE26FhfOhXSdGk53VgzaQGk+Vv/p4BR22VijwtvvzyiNt0USapm7y22wP+vBhNo/uQlYE6+tdZZV81+zWSOxr4WJnBbGSHaS6iVNdrkM/NDTHLEtgglh7+S4Z2GIWztKICOJAiDFJ23+1QZNaf3706bW+sPtuYGimHH02YohR0ZPJtYPSjslqbI+z6CkcRvAqJsQSg8lbEG6lbeN503Y1QogR10xJjqDQz5iE9AlVTtRvNRZ5+hOQUGc9XdedbqGuHs/IkAOJ5x1cB6seyWpzbM5+pQ7uL6qQv2US8gFA/hV8DIIobuv1DAJE6aj2HqeYoSOEE5N3PYDapZYhA8PPzTpBnf8cI9OIidKcR9hV9UDKxYm4ZW52KXQzAF1eYGXvcaaFEJ7e9NICmop6g4D3v4R7ImBJta2B5vtz8hl8tTYr5U5B1t3htCceP78d2c2S6sopLZJ5Zoo2YZxsGLlq+f1ZUD52NZSxPBJn+1rW9aIXaRAqk52R6IgVyXi8AcmZL1ibWbqvVn4IjuByiqtaT2WjJbKneq4DzTBI8ZWXLG6GvlsOI6kR6HFJ0kl8csfaQO/x2CvY', 
'checksum': 'a33e41a8f33db4b18980f5a4f3433c1958058bbce6f3de6663e251b3f87b3f6f', 
'refundResult': '', 'externalTransactionId': 'MSISaee72e31e0094506843b29ce0c6ee528AYA'}


def decrypt_aes(data, key):
    try:
        import pdb;pdb.set_trace()
        decrypt_key = key.encode('utf-8')
        data = base64.b64decode(data)

        # Create AES cipher object with ECB mode
        cipher = AES.new(decrypt_key, AES.MODE_ECB)

        # Decrypt the data
        decrypted_data = unpad(cipher.decrypt(data), AES.block_size).decode('utf-8')
        
        return decrypted_data

    except Exception as e:
        print(e)
        # Handle the exception as needed
        return None


decrypted_data = decrypt_aes(
    val['paymentResult'], 'PQnMsxy2UPIVDoL6Gp3HAplr2e7WzYiz')
import pdb;pdb.set_trace()
if decrypted_data:
    print("Decrypted data:", decrypted_data)
else:
    print("Decryption failed.")