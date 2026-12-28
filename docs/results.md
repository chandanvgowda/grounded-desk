## Domain model 

- Parameter count: 3.21M (n_embd 256, n_head 4, n_layer 4, dropout 0.1)
- Iterations: 2000 (reduced from 5000 to finish in reasonable time)
- Final train loss: 0.0643, val loss: 0.0657
- Data: product_descriptions.txt, 200 lines generated from 8 products
- Limitation: the dataset is small and repetitive, so the low loss reflects memorization of templates rather than real language learning. Samples are product-like but repetitive and sometimes misspelled ("Tor wrench").
- Deviation from guide: the guide's 448/8/8 settings were not used because training was too slow on the Colab T4.

## Intent classifier 

- Accuracy: [your accuracy]
- Macro F1: [your macro F1]
- Per-class F1: compliance [x], hot_lead [x], order_status [x], other [x], pricing [x], product_spec [x]
- Limitation: the training data is generated from templates, so these scores are too high. Real customer messages will be more varied. The guide asks for 50 varied messages per label from Google AI Studio to test this, which is not done yet.
- Retrieval recall@5: 1.00 (30/30)

- Retrieval recall@5: 1.00 (30/30)
