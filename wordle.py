from letter_state import LetterState

class Wordle:

    MAX_ATTEMPTS = 6
    WORD_LENGTH = 5
    VOIDED_LETTER = "*"

    def __init__(self, secret: str):
        self.secret: str = secret
        self.attempts = []
        pass
    
    def attempt(self, word: str):
        self.attempts.append(word)

    def guess(self, word: str):
        result = [LetterState(char) for char in word] #result is a list of objects for each char
        remaining_secret = list(self.secret)

        for i in range(self.WORD_LENGTH):
            letter = result[i] #letters of the guessed word are checked
            if letter.character == remaining_secret[i]: #uses object method to pull out its string value, then checks if letter and position of the guessed word are correct
                letter.is_in_position = True
                remaining_secret[i] = self.VOIDED_LETTER
        
        #for each letter in guessed word, we check if it exists anywhere inside secret word
        for i in range(self.WORD_LENGTH):
            letter = result[i]
            
            #skips the letters that are correct
            if letter.is_in_position:
                continue

            for v in range(self.WORD_LENGTH):
                if letter.character == remaining_secret[v]:
                    remaining_secret[v] = self.VOIDED_LETTER
                    letter.is_in_word = True
                    break

        return result

    @property
    def is_solved(self):
        return len(self.attempts) > 0 and self.attempts[-1] == self.secret #takes the last element of the list, checks if it's equal to the secret
    
    @property
    def remaining_attempts(self) -> int:
        return self.MAX_ATTEMPTS - len(self.attempts)

    @property
    def can_attempt(self):
        return self.remaining_attempts > 0 and not self.is_solved
    
    