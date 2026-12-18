# RL Learning Notes — How Language Models Learn from Their Own Answers

Oct 18, 2026

## 1. RL as SFT with signed weights

For a prompt \(x\) and a response \(y\), the usual supervised fine-tuning (SFT) loss adds up the next-token cross-entropies over the response.

\[
\ell_\theta(y)=-\sum_{t=1}^{T}\log\pi_\theta(y_t\mid x,y_{<t}).
\]

In SFT, the responses come from demonstrations. In on-policy RL, the current model generates its own responses, often called *rollouts*. Suppose we sample \(G\) rollouts and assign each one a weight \(A_i\), its advantage. For a fresh batch, we can implement a policy-gradient step by minimizing

\[
\mathcal L=\frac{1}{G}\sum_{i=1}^{G}A_i\,\ell_\theta(y_i).
\]

This is the sense in which I think of RL as **SFT on the model’s own outputs with signed weights**.

- A positive weight gives a weighted SFT step.
- A negative weight reverses the gradient. Taken alone, a small step lowers the sampled response’s log-likelihood.
- A zero weight removes the response’s direct contribution to this loss.

The equivalence is local. We hold the samples and advantages fixed while differentiating, update the policy, and sample again. Repeatedly minimizing the same negative-weight loss could drive a response’s log-probability toward minus infinity.

## 2. What does the reward measure?

In [RLHF](https://arxiv.org/abs/2203.02155), a reward model typically learns from human preferences. Under the Bradley–Terry model, the probability of preferring response \(a\) over \(b\) is \(\sigma(r_a-r_b)\). A common training objective maximizes expected reward minus a penalty for drifting away from a reference policy.

\[
J(\theta)=\mathbb E_{\pi_\theta}[r]-\beta\,D_{\mathrm{KL}}(\pi_\theta\Vert\pi_{\mathrm{ref}}).
\]

The scale matters. Doubling the rewards while holding \(\beta\) fixed halves the relative strength of the penalty. [DPO](https://arxiv.org/abs/2305.18290) uses the relationship between rewards and policy log-ratios to train directly on preference pairs.

In RL with verifiable rewards (RLVR), a program can check a final answer or run a test suite. What surprised me was how easily a small error in that checker can dominate early training.

Suppose the model solves 1% of problems. The checker accepts every correct answer and 2% of wrong ones. Out of 10,000 attempts, it rewards 100 correct answers and 198 wrong ones. **Only a third of the rewarded answers are correct.** If those false positives share a shortcut, the model has a strong incentive to learn it.

## 3. How a zero reward gets a negative weight

Even a perfect checker leaves a puzzle. If it only returns 0 or 1, where does the negative sign in our loss come from?

The key is a **baseline**. In actor–critic [PPO](https://arxiv.org/abs/1707.06347), a value function estimates the expected return from each prefix. An outcome can be worse than expected even when its reward is zero. PPO also clips its surrogate objective when reusing samples. This limits the incentive to push the probability ratio farther in a favorable direction, though the ratio itself can still move beyond the clipping interval.

Outcome-supervised [GRPO](https://arxiv.org/abs/2402.03300) uses other responses to the same prompt as a baseline. For binary rewards with a group success fraction \(0<p<1\), standardizing by the population standard deviation gives

\[
A_i=\frac{r_i-p}{\sqrt{p(1-p)}}.
\]

If two of eight attempts pass, each success gets \(+\sqrt3\) and each failure gets \(-1/\sqrt3\). The weights sum to zero. The gradients generally don’t, because the responses differ.

If all eight attempts fail, the group provides no contrast. With the usual numerical safeguard in the denominator, all eight advantages are zero.

## 4. What can a mistake teach the model?

Suppose the model samples a wrong token. Without a target answer, how does it decide which alternatives to favor?

Let \(z\) be the logits, \(\pi=\mathrm{softmax}(z)\), and \(e_a\) the one-hot vector for the sampled token \(a\). The ascent direction in logit space is

\[
A\nabla_z\log\pi_a=A(e_a-\pi).
\]

When \(A<0\), the sampled logit falls. Each alternative logit rises in proportion to its current probability. So the model’s existing preferences help decide where the update goes. If it already has several plausible solutions, suppressing one mistake can leave room for more than one correct answer.

[Zhu et al.](https://arxiv.org/abs/2506.01347) found an interesting example in math reasoning. In one experiment, training only on failures raised pass@1 from 63.2% to 75.7% while preserving pass@256 at 96.9%. Training only on successes raised pass@1 to 74.1%, but pass@256 fell to 91.2%.

Here, pass@\(k\) measures how often at least one of \(k\) attempts succeeds. Looking only at the first attempt, I would have missed the largest difference between the two methods.

## 5. Why might RL forget less than SFT?

One of my favorite papers, [RL’s Razor](https://arxiv.org/abs/2509.04259), gives an intuitive answer to this question. **On-policy RL learns from responses the policy generates itself, while offline SFT typically learns from responses written by people or generated by other models.** So it makes sense that, for the same improvement on a new task, RL often changes the model’s response distribution less than SFT does.

Suppose my model already knows two ways to solve a problem. It generates one correct solution 8% of the time and the other 2% of the time. If I sample from the model and keep only correct answers, I preserve those **4:1 odds** in expectation. If an expert demonstrates only the second solution, SFT pushes the model to favor the approach it rarely uses, even though both work equally well.

The authors measured this shift on new-task prompts using \(D_{\mathrm{KL}}(\pi_{\mathrm{new}}\Vert\pi_0)\), where \(\pi_0\) is the starting policy. Larger shifts were associated with more forgetting. What convinced me was that even training only on the model’s own correct answers preserved earlier skills about as well as GRPO did. **Where the answers came from mattered more in that experiment than whether the model also learned from mistakes.**

## 6. Which tokens get the credit?

Imagine a 2,000-token solution with a single arithmetic mistake near the end. Outcome-supervised GRPO gives every token the same advantage. How much of the correct reasoning gets penalized?

Consider the eight rollouts from Section 3. Suppose they all begin with the same calculation. At each shared position, the prefix \(s_t\) and sampled token \(y_t\) are identical. On a fresh on-policy step with equal token weights, their contributions cancel exactly.

\[
\sum_i A_i\nabla_\theta\log\pi_\theta(y_t\mid s_t)
=\left(\sum_i A_i\right)\nabla_\theta\log\pi_\theta(y_t\mid s_t)=0.
\]

Once the paths diverge, that guarantee disappears. Even if two responses later use the same words, the model sees different prefixes.

Confidence also matters. From Section 4, the derivative of a sampled token’s log-probability with respect to its own logit is \(1-\pi_a\). At probabilities of 0.99 and 0.5, the derivatives differ by a factor of 50.

[Beyond the 80/20 Rule](https://arxiv.org/abs/2506.01939) found that updating only the highest-entropy 20% of positions could match or outperform full-token updates in several reasoning experiments. Entropy measures uncertainty, though. A model can be very confident about the arithmetic mistake that costs it the entire problem.

## 7. How response length changes the update

There’s a catch in the cancellation argument. What counts as *equal token weights*?

Original GRPO averages over the tokens of each response before averaging across responses. Let \(u_{i,t}\) denote the loss contribution of token \(t\) in response \(i\). Two ways to aggregate the same terms are

\[
\begin{aligned}
\mathcal L_{\mathrm{response}}
&=\frac1G\sum_i\frac1{T_i}\sum_t u_{i,t},\\
\mathcal L_{\mathrm{token}}
&=\frac{\sum_i\sum_t u_{i,t}}{\sum_i T_i}.
\end{aligned}
\]

Consider two rollouts with opposite advantages of equal magnitude. One ends after 100 tokens, the other after 1,000. Under response averaging, each shared token in the shorter answer gets **ten times the weight** of its counterpart. Their gradients no longer cancel. On incorrect responses, this weighting dilutes the per-token penalty for longer answers, a bias analyzed in [Dr. GRPO](https://arxiv.org/abs/2503.20783).

Batch-wide token averaging restores equal coefficients, though longer responses contribute more terms overall.

The generation cap matters too. If every truncated answer gets zero reward, a correct approach that needs 2,100 tokens always fails under a 2,000-token budget. The model may learn to finish sooner on hard problems even when a few more steps would help.

## 8. How much can one bit tell us?

I keep coming back to that 2,000-token solution. The shared prefix explains where gradients can cancel, but I’d still like to know exactly what the arithmetic mistake cost us.

For a token \(a_t\) at prefix \(s_t\), the quantity I’d like to estimate is

\[
A^\pi(s_t,a_t)
=\mathbb E[R\mid s_t,a_t]-\mathbb E[R\mid s_t].
\]

How much does choosing this token change the expected outcome compared with letting the policy sample as usual? In both cases, the same policy generates the rest of the answer.

Standard REINFORCE can recover the corresponding policy gradient in expectation from terminal rewards alone. The difficulty is estimating it reliably from a finite batch. A binary verdict carries at most one bit of feedback about the entire solution.

That leaves me with a question. **Can we give the model more useful feedback at each decision while still letting it explore its own solutions?**

A critic can estimate the value of a prefix. Process supervision can flag a faulty step. On-policy distillation can tell us where a teacher disagrees with the student. I’m particularly interested in when that disagreement predicts a drop in the student’s chance of success.
