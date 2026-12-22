# Question bank

15 questions in total.

## Multiple choice (4)

**MC1.** What is the primary consequence of overfitting in a model?

A) It performs well on training data but poorly on new data.  
B) It performs well on new data but poorly on training data.  
C) It ignores the noise in the training data entirely.  
D) It always increases the size of the model coefficients.  

Correct answer: A. Overfitting happens when a model learns the training data and its noise too closely, causing good performance on training data but poor performance on new data.
*From quiz_mixed.json, verification: passed*

**MC2.** In the median voter model, what does the median represent in a democracy?

A) The winner of a plurality vote where each value runs as a candidate.  
B) The total value per individual voter.  
C) The value which is unbeatable by an absolute majority.  
D) The most common value chosen by voters.  

Correct answer: C. The notes state that the median is the value which is unbeatable by an absolute majority, where half of the people prefer higher and the other half lower values.
*From quiz_mixed.json, verification: passed*

**MC3.** What is the primary purpose of regularisation in machine learning models?

A) To add a penalty on large coefficients to reduce overfitting  
B) To split the data into several folds for cross-validation  
C) To learn the training data including its noise more closely  
D) To increase the number of features in the dataset  

Correct answer: A. Regularisation adds a penalty on large coefficients to specifically reduce overfitting, which happens when a model learns training data noise too closely.
*From quiz_mixed.json, verification: passed*

**MC4.** In the philosophy of aggregation, what does the median represent in a democratic vote where each value is represented by one voter preferring it?

A) The winner of a plurality vote where each value runs as a candidate  
B) The total value per individual voter  
C) The value which is unbeatable by an absolute majority  
D) The most common value chosen across all voters  

Correct answer: C. According to the median voter model, the median represents the value that is unbeatable by an absolute majority, where half of the people prefer higher and the other half lower values.
*From quiz_mixed.json, verification: passed*

## True/false (5)

**TF1.** Regularisation adds a penalty on large coefficients to reduce overfitting.

Answer: True. The notes explicitly state that regularisation adds a penalty on large coefficients to reduce overfitting.
*From quiz_mixed.json, verification: passed*

**TF2.** The three 4-quantiles are called percentiles.

Answer: False. The notes state that the three 4-quantiles are called quartiles, while 100-quantiles are called percentiles.
*From quiz_mixed.json, verification: passed*

**TF3.** The second quartile is defined as the mode of the distribution.

Answer: False. According to the notes, the second quartile is the median, not the mode.
*From quiz_mixed.json, verification: passed*

**TF4.** Descriptive statistics are solely concerned with properties of the observed data, whereas inferential statistics involve the inference of properties of an underlying distribution given sampled observations from a larger population.

Answer: True. The notes explicitly state that descriptive statistics are solely concerned with observed data properties, while inferential statistics infer properties of an underlying distribution from a larger population.
*From quiz_mixed.json, verification: passed*

**TF5.** For an even number of observations, the median is calculated as the mean of the two most central numbers.

Answer: True. The notes confirm that for n even, there are two middlemost values and the median is the mean of those two central numbers.
*From quiz_mixed.json, verification: passed*

## Short answer (6)

**SA1.** How many cut points of interest are there for q intervals in quantiles?

Model answer: There are q - 1 cut points of interest. The notes state that for q intervals there are q - 1 cut points of interest.
*From quiz_mixed.json, verification: passed*

**SA2.** What is the definition of variance according to the notes?

Model answer: Variance is the mean of the squared deviation from the mean. The notes define variance as the mean of the squared deviation from the mean, given by the formula Var(x) = (1/n) sum((xi - mu)^2).
*From quiz_mixed.json, verification: passed*

**SA3.** What does the median represent in terms of data values?

Model answer: The median represents the value such that half of the values are lower and higher. The notes define the median as the value such that half of the values are lower and higher.
*From quiz_mixed.json, verification: passed*

**SA4.** What is the formula for Mean Absolute Deviation (MAD) given in the notes?

Model answer: MAD(x) = (1/n) * sum from i=1 to n of |xi - mu| The notes define MAD as the mean of the absolute deviation from the mean: MAD(x)=1n sum of |xi-mu|.
*From quiz_mixed.json, verification: passed*

**SA5.** How many cut points of interest are there for q intervals when dividing numbers into q-quantiles?

Model answer: There are q-1 cut points of interest for q intervals. The notes state that q-quantiles divide numbers into q intervals, and for q intervals there are q-1 cut points of interest.
*From quiz_mixed.json, verification: passed*

**SA6.** What is the formula for the Mean Absolute Deviation (MAD) given in the notes?

Model answer: MAD(x) = (1/n) * sum from i=1 to n of |xi - mu| The notes define Mean Absolute Deviation (MAD) as the mean of the absolute deviation from the mean: MAD(x)=1n sum(|xi - mu|).
*From quiz_mixed.json, verification: passed*
