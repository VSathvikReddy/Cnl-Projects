#include <iostream>
#include <sstream>   // stringstream
#include <vector>    // vector
#include <string>    // string
#include <functional> // if you switch to std::function later
#include <cmath>     // math ops (pow, abs, etc.)
#include <algorithm> // Required for __gcd
#include <cstring>
using namespace std;

#define MOD 1'000'000'007

/////////////////////////////////////////////////////////////////////////////////////////////////////////////

class problem{
    public:
    string prompt;
    void (*prob)(string s);
    problem(string _prompt,void f(string s)){
        prompt = _prompt;
        prob = f;
    }
};

//////////////////////////////////////////////////////////////////////////////////////////////////////////////

vector<int> get_ints(string s){
    stringstream stream(s);
    int number;
    vector<int> numbers;
    while (stream >> number) {
        numbers.push_back(number); // Add each extracted integer to the vector
    }
    return numbers;
}
void fetch(stringstream &ss, string& str, int &a, int &b){
    if (!(ss >> str >> a >> b)) {
        cout << "Invalid Input" << endl;
        str = "";
        return;
    }

    string extra;// Optional: check for extra input
    if (ss >> extra) {
        cout << "Invalid Input" << endl;
        str = "";
        return;
    }
}
void fetch(stringstream &ss, string &str, int &a){
    if (!(ss >> str >> a)) {
        cout << "Invalid Input" << endl;
        str = "";
        return;
    }

    string extra;// Optional: check for extra input
    if (ss >> extra) {
        cout << "Invalid Input" << endl;
        str = "";
        return;
    }
}
void fetch(stringstream &ss, string &str){
    if (!(ss >> str)) {
        cout << "Invalid Input" << endl;
        str = "";
        return;
    }

    string extra;// Optional: check for extra input
    if (ss >> extra) {
        cout << "Invalid Input" << endl;
        str = "";
        return;
    }
}
///////////////////////////////////////////////////////////////////////////////////////////////

problem p1("Enter any number of integers with only space between (1e5 > |a[i]|).",[](string s){
    vector<int> num = get_ints(s);
    if (num.size()==0){
        cout<<"No/Wrong Input"<<endl;
        return;
    }
    int n = num.size();
    int odd=0,even=0;
    for(int i=0;i<n;i++){
        if(num[i]%2==0){
            even++;
        }else{
            odd++;
        }
    }
    cout<<abs(even-odd)<<endl;
});

vector<int> string_to_int(string str){
    int n = str.size();
    vector<int> nums(n);
    for(int i=0;i<n;i++){
        nums[i] = (str[i]-'a'+1);
        if(nums[i]>26 || nums[i]<1){
            return vector<int>(0);
        }
    }
    return nums;
}

problem p2("Enter a non-empty string(s) 's'. (s only has lowercase alphabets)",[](string s){
    stringstream ss(s);
    string str;
    fetch(ss,str);
    if(str.empty()){
        return;
    }
    string rev = str;
    reverse(rev.begin(),rev.end());
    int n = str.size();

    vector<int> nums = string_to_int(str);
    vector<int> rev_nums = string_to_int(rev);
    if(nums.size()==0){ cout<<"Invalid string"<<endl;return;}
    nums.push_back(0);
    rev_nums.insert(rev_nums.begin(),0);
    n++;

    for(int i=0;i<n;i++){
        nums[i] = (((nums[i]+rev_nums[i])%26)+1)%26;
        cout<<(char)(nums[i]+'a');
    }cout<<endl;

});

problem p3("Enter a non-empty string(s) 's'. (s only has lowercase alphabets)",[](string s){
    stringstream ss(s);
    string str;
    fetch(ss,str);
    if(str.empty()){
        return;
    }

    vector<char> a = {'q','w','e','r','t','y','u','i','o','p','a','s','d','f','g','h','j','k','l','z','x','c','v','b','n','m'};
    vector<int> nums = string_to_int(str);
    int n = nums.size();
    for(int i=0;i<n;i++){
        cout<<a[nums[i]-1];
    }cout<<endl;

});

#define MAX_SIZE 1000005
vector<int> primes;

void SieveOfEratosthenes(vector<int>& primes){

    bool IsPrime[MAX_SIZE];
    memset(IsPrime, true, sizeof(IsPrime));

    for (int p = 2; p * p < MAX_SIZE; p++) {
        if (IsPrime[p] == true) {
            for (int i = p * p; i < MAX_SIZE; i += p)
                IsPrime[i] = false;
        }
    }

    for (int p = 2; p < MAX_SIZE; p++)
        if (IsPrime[p])
            primes.push_back(p);
}


problem p4("Enter a positive integer 'n'.(n < 500)",[](string s){
    vector<int> nums = get_ints(s);
    if(nums.size()!=1 || nums[0]>=500 || nums[0]<0){
        cout<<"No/Wrong Input"<<endl;
        return;
    }

    cout<<primes[nums[0]]*2<<endl;

});

problem p5("Enter two positive integers 'a b'.(a,b < 50)",[](string s){
    vector<int> nums = get_ints(s);
    if(nums.size()!=2 || nums[0]>=50 || nums[0]<0 || nums[1]>=50 || nums[1]<0){
        cout<<"No/Wrong Input"<<endl;
        return;
    }

    long long out=0;
    for(int i=0;i<nums[0];i++){
        out = nums[1] + 2*out;
    }cout<<out<<endl;
});



/////////////////////////////////////////////////////////////////////////////////////////////////////////////


int main() {
    SieveOfEratosthenes(primes);
    problem problems[] = {p1,p2,p3,p4,p5};
    int state = 0;
    string s;
    int n_probs = sizeof(problems)/sizeof(problem);
    while(true){
        if(state == 0){
            cout << "Enter question number: (1 to " << n_probs << "): " << endl;
        }
        else{
            cout << problems[state-1].prompt << endl;
        }
        try {
            getline(cin,s);
            if (s == "-1") {
                state = 0;
                cout << "Exiting to Main Menu" << endl;
            } else if (state == 0) {
                state = stoi(s);
                cout << "Entered problem " << s << endl;
            } 
            else{
                problems[state-1].prob(s);
            }
        } catch (const exception& e) {
            cout << "EOF or invalid input" << endl;
            state = 0;
        }
    }
    return 0;
}